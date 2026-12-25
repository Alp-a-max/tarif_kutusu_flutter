# TarifKutusu Flutter 1.4

Orijinal Android uygulamasından bağımsız Flutter/Dart projesi. Android paket adı `com.example.tarif_kutusu_flutter`. Eski uygulamanın paketini ve kaynaklarını değiştirmez.

## 1.4 ile gelenler

- İlk açılışta renk ve görünümü, aşçı adını, altı profil simgesinden birini, pişirme yazı boyutunu ve sallayarak tarif seçimini ayarlayın. Sevdiğiniz kategorileri belirleyip 48 yemek arasından favorilerinizi seçin. Bu seçimler Keşfet sıralamasını etkiler.
- Mevcut kullanıcılar **Profilim → Soframı kişiselleştir** yoluyla aynı ekranı açabilir. **Profil değiştir veya ekle** ile başka bir aşçı oluşturun. Tarifler ortak, favoriler, raflar, tarif düzenlemeleri, notlar, tercihler ve rozetler profile özeldir. Profiller cihazda tutulur. Parola veya hesap doğrulaması yoktur. İlk profil eski yerel kaydı kullanır.
- **Profilim → Ödüllerim** altında 16 rozetin açtığı unvanlardan birini takın. Çelik fırınla başlarsınız. 1, 3, 6 ve 10 rozetle Ladin, Vişne, Gece ve Bakır açılır. Kazandığınız rozetler kalıcıdır. Rozete dokunarak ilerlemenizi görebilirsiniz.
- Bir pişirme sayacı başlatın. Fırındaki yemeği yakından görmek için kapağa dokunun. Süre dolduğunda kapak açılır. Animasyon bir zaman göstergesidir. Yemeğin pişip pişmediğini kontrol edin. Süre verilmeyen adımlarda serbest sayacın süresini kendiniz belirleyin. Sayaçlar tüm profillerde ortaktır.
- Uygulama simgesindeki ve aşçı kartındaki logo kullanıcı tarafından sağlanmıştır. Orijinal logo dosyası `assets/images/tarifkutusu.jpg` içinde yer alır. Tarif fotoğraflarının lisansları ayrı listelenmiştir.

## Çalıştırma

Bu bilgisayara Flutter 3.50.3 / Dart 3.14.3, çalışma alanının `work/flutter` dizinine kuruldu. `flutterw` bu kurulumu otomatik bulur. Başka bilgisayarda PATH üzerindeki Flutter’ı veya `FLUTTER_SDK` değişkenini kullanır.

```sh
./flutterw pub get
./flutterw analyze
./flutterw test
./flutterw devices
./flutterw run -d emulator-5554
```

Proje Android hedefini içerir. Android Studio ve SDK gerekir. Kullanılan paketlerin kesin sürümleri `pubspec.lock` dosyasında kayıtlıdır. Dart 3.14.3 veya üzeri gerekir. Flutter 3.50.3 ile doğrulandı. Material bileşenleri bu Flutter sürümünde `material_ui` paketindedir.

## Test ve APK

```sh
./flutterw test integration_test/app_test.dart --no-uninstall -d emulator-5554
python3 tools/test_migration.py
./flutterw build apk --release
```

APK: `build/app/outputs/flutter-apk/app-release.apk`. Paket Android 7.0 ve üzeri için ARM32, ARM64 ve x86_64 kodlarını içerir. Geliştirme anahtarıyla imzalıdır. Mağaza yayını için üretim imzası ayrıca yapılandırılmalıdır. Fiziksel cihaz veya diğer Android sürümleri bu çalışmada test edilmedi.

Entegrasyon testini yalnızca ayrı, boş bir test emülatöründe çalıştırın. Test geçici kayıtlar oluşturur ve sonunda önceki tercihleri geri yazar. Kesinti halinde bu işlem tamamlanmayabilir. Flutter test aracının kurulu paketi kaldırmasını önlemek için komutta `--no-uninstall` seçeneği bulunur. Testten sonra uygulama giriş noktasına dönmek için aynı emülatörde `./flutterw run` komutunu çalıştırın. Orijinal uygulamanın verilerine dokunmaz.

## Kaynak yapısı

- `lib/models.dart`: tarif kataloğu, Türkçe arama, filtreler, gram/porsiyon ve besin hesapları.
- `lib/store.dart`: yerel kayıtlar, görev/rozet kuralları ve pişirme ilerlemesi.
- Tema, gezinme, dokunma ve alt panel davranışları `lib/main.dart` ile `lib/design.dart` içinde tanımlanır.
- `lib/discover.dart`, `lib/platter.dart` ve `lib/instruments.dart` keşif ekranını, fihristi, döner tabağı ve tepsiyi oluşturur.
- `lib/recipe.dart`, `lib/cooking.dart`, `lib/compare.dart` ve `lib/profile.dart` tarif düzenleme, pişirme, karşılaştırma ve aşçı defterini içerir.
- `assets/data/recipes.json`: 48 tarif, 167 malzeme (su dâhil), 144 ana pişirme adımı ve tahmini besin değerleri.
- `assets/images`: 233 JPEG fotoğraf, SVG damgalar ve çizgi simgeleri.
- `assets/fonts`, `licenses`: özgün Manrope/Newsreader fontları ve lisansları.
- `android/.../MainActivity.kt`: ekranı açık tutma, konuşma tanıma ve ivmeölçer bağlantıları.
- `test`, `integration_test`, `tools/test_migration.py`: otomatik doğrulamalar.

## Eski yerel verilerin aktarımı

Android, farklı paketlerin özel verilerini birbirinden yalıtır. Bu nedenle yeni paket eski uygulamanın kayıtlarını kendiliğinden okuyamaz. `tools/migrate_android.py` orijinal **debug** kurulumunun dört SharedPreferences dosyasını ADB `run-as` ile salt okunur olarak dışa aktarabilir. Hedef debug uygulamasına kopyalamadan önce hedef kayıtlarını yedekler. Eski uygulamaya yazmaz.

```sh
# Önce yalnızca dışa aktar. dosya kişisel kayıt içerebilir.
python3 tools/migrate_android.py --adb /Users/alperen/Library/Android/sdk/platform-tools/adb --output legacy-export.json

# Sonra yeni Flutter debug uygulamasına uygula.
python3 tools/migrate_android.py --adb /Users/alperen/Library/Android/sdk/platform-tools/adb --output legacy-export.json --apply
```

Birden fazla cihaz varsa `--serial emulator-5554` ekleyin. Her iki debug uygulaması aynı cihazda kurulu olmalıdır. Release uygulamalarında Android `run-as` kullanımına izin vermez. Araç eski profil, favoriler, denenen tarifler, görevler, rozetler, tercihler ve yarım kalan pişirme oturumlarını dönüştürür. Eski uygulamanın kalıcı kaydetmediği arama/mutfak seçimlerini geri getiremez.

Yeni kayıtlar Android SharedPreferences içinde `flutter.tarifkutusu.v1` anahtarı altında sürümlenmiş JSON olarak saklanır. Tarif kataloğu uygulama varlığıdır. harici sunucu veya SQL veritabanı kullanılmaz. Eski uygulamada bulunmayan API bağlantısı eklenmedi.

## Temel etkileşimler

Keşfet’te tabağa dokunarak tarifi açın. Sağa veya sola kaydırarak seçkiyi değiştirin. Tarifler’de harfe göre süzebilir veya fotoğraf görünümüne geçebilirsiniz. Mutfağım’da bir malzemeyi seçmek için üzerine dokunun ya da basılı tutup tepsiye bırakın.

Tarifi düzenle ekranındaki cetvelde her çentik bir porsiyona veya 10 grama karşılık gelir. Sayıya dokunmak doğrudan giriş panelini açar. Porsiyonu değiştirmek yemeği böler. Gramları yeniden hesaplamak için ölçekleme düğmesini kullanın. Pişirmede fotoğrafları kaydırarak adım değiştirin. Saat kadranını çevirmek süreyi birer dakika ayarlar.

Terazi seçilen ölçütte yüksek değerin olduğu tarafa eğilir. Ekrandaki sayılar tahmini demo verisidir. Profilde seçilen damga uygulamanın vurgu rengini de belirler.

Sistem hareket azaltmayı istediğinde özel geçiş süreleri sıfırlanır. Sayaçlar ayrı bir yerel kayıt altında saklanır. Uygulamanın kapalı olduğu süre, tekrar açıldığında bitiş saatinden hesaplanır. Uygulama kapalıyken sistem alarmı veya bildirim gönderilmez.

## Yeni özellikler

- Keşfet sayfası yerel saate göre sıralanır. Tabak çarkını yatay çevirin, yukarı sürükleyerek tarifi açın. Sallama ve karıştırma düğmesi yeni bir tarif seçer.
- Tarifler’de kitap simgesine dokunun. Sayfaları kaydırın, ayraç ekleyin. Sağ kenarı sola çekerek veya Kategoriler düğmesiyle fihristi açın.
- Mutfağım’da rafları kaydırın, malzemeleri arayın ve tepsiye taşıyın. Son kullanma tarihlerini elle girin. Kurtar beni, bugünden itibaren üç gün içinde tarihi dolacak ürünleri değerlendirir. Tarihi geçmiş ürünler mevcut sayılmaz.
- Tarif ayrıntısında eksikleri alışveriş listesine ekleyin. Satın aldıklarınızı tepsiye taşıyın. Malzeme alternatifleri öneri niteliğindedir. Miktarları veya besin hesabını otomatik değiştirmez.
- Profilim altında Takvim ve koleksiyonlar bölümünü açın. Yeni tamamlanan tarifler o güne kaydedilir. Tarih bilgisi bulunmayan önceki denemelere tarih atanmaz. Tercihlerim üzerinden koyu görünümü ve sallamayı ayarlayın.
- Pişirmede genişletme simgesi fotoğrafı tam ekrana taşır. Sağa ve sola kaydırarak adım değiştirin. Süreye dokunarak kadranı açın. Etkin sayaçları üstteki mutfak adasından yönetin.
- Mikrofon simgesi sesli modu açıklar. Dinlemeyi başlat ile izin istenir. İleri, geri, süreyi başlat, duraklat ve dinlemeyi kapat komutları desteklenir. Sessizlikte veya uygulamadan ayrıldığınızda dinleme durur. Android tanıma hizmeti çevrimdışı çalışmayı tercih eder, sağlayıcı ağ kullanabilir. Uygulama ses kayıtlarını saklamaz.
- İlk açılışta görünümü, dört vurgu renginden birini ve sevdiğiniz yemekleri seçin. Atla ile mevcut seçimler korunur. Profilim altında Soframı kişiselleştir ile seçimleri değiştirebilirsiniz.
- Her tarifte sunum dâhil 5–8 kare bulunur. Bir fotoğrafa dokunarak orijinal oranında açın. Parmaklarınızı ayırarak büyütün veya alttan kare seçin. Adımlar teknik, doku, sunum ve malzeme örnekleri içerir. Aynı tarif içindeki kareler farklıdır. Farklı tariflerde aynı işlemi gösteren kareler tekrar kullanılabilir.
- Videolar YouTube üzerinden açılır. İnternet bağlantısı gerekir. Ölçü ve yöntemler farklı olabilir. Fotoğraflar, yazılı tarif ve ipuçları çevrimdışı çalışır.
- Dolap 166 seçilebilir ürün, 9 grup ve 28 raf içerir. Son eklenen 88 üründe stok ve tarih takibi yapılabilir. Tariflerde kullanılmayan ürünler doğrudan eşleşme sağlamaz.

## Kataloğu güncelleme

Tarifler çalışma zamanında otomatik yenilenmez. İlk 24 tarif yereldir. İkinci 24 tarifin kaynak sürümleri `tools/catalog/revisions.json` içinde sabitlenir. Betik Wikibooks API üzerinden kaynak metni alır, sürümü ve malzeme satırlarını denetler, düzenlenmiş Türkçe metinleri ve seçilen fotoğrafları birleştirir. Kaynak veya porsiyon değişince Türkçe uyarlama ve miktarlar yeniden incelenmelidir. Yeni tariflerin kapak, yapım fotoğrafları ve video bağlantıları elle doğrulanmalıdır.

```sh
python3 tools/catalog/import_recipes.py --check
python3 tools/catalog/import_recipes.py
python3 tools/catalog/photo_assets.py
```

`photo_assets.py --restore` eksik fotoğrafları Wikimedia Commons’tan indirir ve SHA-256 doğrulaması yapar. Ayrıntılı atıflar ve 48 video bağlantısı [kaynak listesinde](licenses/PHOTOS.md) bulunur. Uygulamada tarif fotoğrafının bilgi düğmesinden de erişilebilir.

Yeni ekranlar ve hareketler `lib/kitchen.dart`, `lib/motion.dart`, `lib/island.dart` ve `lib/clocks.dart` içindedir. Sayaçların anahtarı `tarifkutusu.clocks.v1` olarak belirlendi.
