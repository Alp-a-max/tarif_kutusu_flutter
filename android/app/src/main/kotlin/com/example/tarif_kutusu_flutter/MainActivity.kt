package com.example.tarif_kutusu_flutter

import android.Manifest
import android.content.Intent
import android.content.pm.PackageManager
import android.hardware.*
import android.os.*
import android.speech.*
import android.view.WindowManager
import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodChannel
import kotlin.math.sqrt

class MainActivity : FlutterActivity(), SensorEventListener {
    private lateinit var channel: MethodChannel
    private var speech: SpeechRecognizer? = null
    private var requested = false
    private val handler = Handler(Looper.getMainLooper())
    private var lastShake = 0L
    private var lastPeak = 0L
    private var lastFrame = 0L
    private var failures = 0
    private var tiltX = 0.0
    private var tiltY = 0.0
    private val sensors by lazy { getSystemService(SENSOR_SERVICE) as SensorManager }

    override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
        super.configureFlutterEngine(flutterEngine)
        channel = MethodChannel(flutterEngine.dartExecutor.binaryMessenger, "tarifkutusu/screen")
        channel.setMethodCallHandler { call, result ->
            when (call.method) {
                "recipeVideo" -> {
                    val url = call.arguments as? String
                    if (url == null || !Regex("""https://www[.]youtube[.]com/watch[?]v=[a-zA-Z0-9_-]{11}""").matches(url)) {
                        result.error("url", "Geçersiz video bağlantısı", null)
                        return@setMethodCallHandler
                    }
                    try {
                        startActivity(Intent(Intent.ACTION_VIEW, android.net.Uri.parse(url)))
                    } catch (_: android.content.ActivityNotFoundException) {
                        result.error("browser", "Tarayıcı bulunamadı", null)
                        return@setMethodCallHandler
                    }
                }
                "keepOn" -> {
                    if (call.arguments == true) window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
                    else window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
                }
                "listen" -> if (call.arguments == true) {
                    requested = true
                    failures = 0
                    if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED)
                        listen()
                    else requestPermissions(arrayOf(Manifest.permission.RECORD_AUDIO), 84)
                } else stopVoice()
                else -> { result.notImplemented(); return@setMethodCallHandler }
            }
            result.success(null)
        }
    }

    override fun onResume() {
        super.onResume()
        sensors.getDefaultSensor(Sensor.TYPE_ACCELEROMETER)?.let {
            sensors.registerListener(this, it, SensorManager.SENSOR_DELAY_GAME)
        }
    }
    override fun onPause() {
        sensors.unregisterListener(this)
        super.onPause()
    }
    override fun onStop() {
        if (requested) stopVoice("Sesli mod durduruldu")
        super.onStop()
    }
    override fun onDestroy() {
        stopVoice()
        super.onDestroy()
    }
    override fun onAccuracyChanged(sensor: Sensor?, accuracy: Int) {}
    override fun onSensorChanged(event: SensorEvent) {
        if (!::channel.isInitialized) return
        val (x,y,z) = event.values
        val now = SystemClock.elapsedRealtime()
        val force = sqrt(x*x+y*y+z*z)
        if (force > 22 && now-lastPeak>120) {
            if (now-lastPeak<650 && now-lastShake>1800) {
                channel.invokeMethod("shuffle",null)
                lastShake=now
            }
            lastPeak=now
        }
        tiltX=0.84*tiltX-0.16*x
        tiltY=0.84*tiltY+0.16*y
        if (now-lastFrame>45) {
            lastFrame=now
            channel.invokeMethod("tilt",listOf(tiltX,tiltY))
        }
    }

    override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<out String>, grantResults: IntArray) {
        super.onRequestPermissionsResult(requestCode,permissions,grantResults)
        if (requestCode==84 && requested) {
            if (grantResults.firstOrNull()==PackageManager.PERMISSION_GRANTED) listen()
            else stopVoice("Mikrofon izni verilmedi")
        }
    }
    private fun stopVoice(message:String?=null) {
        requested=false
        handler.removeCallbacksAndMessages(null)
        val old=speech
        speech=null
        old?.cancel()
        old?.destroy()
        if (message!=null) channel.invokeMethod("stopped",message)
    }
    private fun listen() {
        if (!requested) return
        try {
            if (!SpeechRecognizer.isRecognitionAvailable(this)) {
                stopVoice("Cihazda konuşma tanıma hizmeti bulunamadı")
                return
            }
            if (speech==null) {
                speech=SpeechRecognizer.createSpeechRecognizer(this)
                val owner=speech
                speech?.setRecognitionListener(object:RecognitionListener {
                    override fun onReadyForSpeech(params:Bundle?) {}
                    override fun onBeginningOfSpeech() {}
                    override fun onRmsChanged(rms:Float) {}
                    override fun onBufferReceived(buffer:ByteArray?) {}
                    override fun onEndOfSpeech() {}
                    override fun onPartialResults(partial:Bundle?) {}
                    override fun onEvent(eventType:Int,params:Bundle?) {}
                    override fun onError(error:Int) {
                        if (!requested || owner!==speech) return
                        if ((error==SpeechRecognizer.ERROR_NO_MATCH || error==SpeechRecognizer.ERROR_SPEECH_TIMEOUT) && ++failures<4)
                            handler.postDelayed({ listen() },650)
                        else stopVoice(if(failures>=4) "Sesli mod bekleme süresi doldu" else "Ses tanıma açılamadı. Türkçe dil paketini ve bağlantını kontrol et.")
                    }
                    override fun onResults(bundle:Bundle?) {
                        if (!requested || owner!==speech) return
                        failures=0
                        val text=bundle?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)?.firstOrNull()
                        if (text!=null) channel.invokeMethod("voice",text)
                        handler.postDelayed({ listen() },500)
                    }
                })
            }
            val intent=Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
                .putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL,RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                .putExtra(RecognizerIntent.EXTRA_LANGUAGE,"tr-TR")
                .putExtra(RecognizerIntent.EXTRA_PREFER_OFFLINE,true)
            speech?.startListening(intent)
        } catch (_: Exception) { stopVoice("Ses tanıma kullanılamıyor") }
    }
}
