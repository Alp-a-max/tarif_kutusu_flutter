import 'dart:math' as math;
import 'dart:async';
import 'dart:ui' show ImageFilter, FontFeature;

import 'package:material_ui/material_ui.dart';
import 'package:cupertino_ui/cupertino_ui.dart'
    show CupertinoIcons, CupertinoPageRoute, CupertinoSwitch;
import 'package:flutter/physics.dart';
import 'package:flutter/gestures.dart' show DragStartBehavior;
import 'package:flutter/services.dart';
import 'package:flutter_svg/flutter_svg.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'models.dart';
import 'store.dart';
import 'clocks.dart';

part 'design.dart';
part 'instruments.dart';
part 'platter.dart';
part 'discover.dart';
part 'recipe.dart';
part 'album.dart';
part 'guide.dart';
part 'welcome.dart';
part 'house.dart';
part 'oven.dart';
part 'cooking.dart';
part 'compare.dart';
part 'profile.dart';
part 'kitchen.dart';
part 'island.dart';
part 'motion.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  final book = await Book.load();
  runApp(Household(book, await SharedPreferences.getInstance()));
}

// The app has a single window and one shared palette across all routes.
bool _night = false;
Color get mist => _night ? const Color(0xff10141b) : const Color(0xfff0f2f6);
Color get snow => _night ? const Color(0xff202731) : const Color(0xfffafbfe);
Color get ink => _night ? const Color(0xffeef1f6) : const Color(0xff181e29);
Color get muted => _night ? const Color(0xffb3becd) : const Color(0xff596373);
Color get line => _night ? const Color(0xff39404d) : const Color(0xffdce1e9);
const slate = Color(0xff405979);
const sealNames = ['Pot', 'Compass', 'Tomato', 'Apron'];
const sealLabels = ['Lavanta', 'Ladin', 'Sumak', 'Arduvaz'];
const palette = [
  Color(0xff695778),
  Color(0xff396461),
  Color(0xff804f61),
  slate,
];
const nightPalette = [
  Color(0xffccbada),
  Color(0xffa4cac6),
  Color(0xffd6b3bc),
  Color(0xffabc0dd),
];
Color accent(AppStore s) =>
    (s.dark ? nightPalette : palette)[sealNames.indexOf(s.seal).clamp(0, 3)];
const badgeTitles = [
  'İlk Tarif',
  'Tarif Kaşifi',
  'Favori Seçimi',
  'Görev Ustası',
  'Lezzet Avcısı',
  'Dolu Dolap',
  'İlk Not',
  'Hazır Sofra',
  'Usta Eli',
  'Koleksiyoncu',
  'Üç Gün',
  'Mutfak Yazarı',
  'Şefin İmzası',
  'Gurme',
  'Yedi Gün',
  'Baş Aşçı',
];
const badgeDescriptions = [
  'Bir tarif dene.',
  'Üç farklı tarif dene.',
  'Bir tarif favorile.',
  'Bir mutfak görevi tamamla.',
  'Beş favori biriktir.',
  'Dolabına on malzeme ekle.',
  'Bir tarife not yaz.',
  'İki mutfak görevini de tamamla.',
  'On farklı tarif dene.',
  'Bir koleksiyona tarif ekle.',
  'Üç farklı gün yemek yap.',
  'Beş farklı tarife not yaz.',
  'Yirmi farklı tarif dene.',
  'On favori biriktir.',
  'Yedi farklı gün yemek yap.',
  'Katalogdaki 48 tarifi de dene.',
];
const titles = [
  'Yeni Aşçı',
  'Kaşif',
  'Tadımcı',
  'Görev Ustası',
  'Lezzet Avcısı',
  'Kiler Ustası',
  'Çırak Yazar',
  'Sofra Ustası',
  'Şef',
  'Koleksiyoncu',
  'Müdavim',
  'Mutfak Yazarı',
  'Usta Şef',
  'Gurme',
  'Haftanın Şefi',
  'Baş Aşçı',
];

class TarifApp extends StatelessWidget {
  final Book book;
  final AppStore store;
  const TarifApp({super.key, required this.book, required this.store});
  @override
  Widget build(BuildContext context) => ListenableBuilder(
    listenable: store,
    builder: (context, _) {
      _night = store.dark;
      final tint = accent(store);
      final colors =
          ColorScheme.fromSeed(
            seedColor: tint,
            brightness: store.dark ? Brightness.dark : Brightness.light,
          ).copyWith(
            surface: mist,
            primary: tint,
            onPrimary: snow,
            onSurface: ink,
            onSurfaceVariant: muted,
            outlineVariant: line,
            surfaceTint: Colors.transparent,
            secondaryContainer: Color.lerp(mist, tint, .13),
          );
      return MaterialApp(
        debugShowCheckedModeBanner: false,
        title: 'TarifKutusu',
        locale: const Locale('tr', 'TR'),
        supportedLocales: const [Locale('tr', 'TR')],
        localizationsDelegates: GlobalMaterialLocalizations.delegates,
        theme: ThemeData(
          colorScheme: colors,
          fontFamily: 'Manrope',
          scaffoldBackgroundColor: mist,
          splashFactory: NoSplash.splashFactory,
          dividerColor: line,
          iconTheme: IconThemeData(color: ink),
          appBarTheme: AppBarTheme(
            backgroundColor: mist,
            foregroundColor: ink,
            centerTitle: true,
            elevation: 0,
            scrolledUnderElevation: 0,
            titleTextStyle: TextStyle(
              fontFamily: 'Manrope',
              fontSize: 17,
              fontWeight: FontWeight.w700,
              color: ink,
            ),
          ),
          snackBarTheme: SnackBarThemeData(
            backgroundColor: ink,
            contentTextStyle: TextStyle(color: snow, fontFamily: 'Manrope'),
            behavior: SnackBarBehavior.floating,
            shape: StadiumBorder(),
          ),
          inputDecorationTheme: InputDecorationTheme(
            filled: true,
            fillColor: snow,
            hintStyle: body(15, muted),
            border: OutlineInputBorder(
              borderRadius: rad(19),
              borderSide: BorderSide.none,
            ),
            focusedBorder: OutlineInputBorder(
              borderRadius: rad(19),
              borderSide: BorderSide(color: tint),
            ),
          ),
        ),
        builder: (c, child) => AnnotatedRegion<SystemUiOverlayStyle>(
          value:
              (store.dark
                      ? SystemUiOverlayStyle.light
                      : SystemUiOverlayStyle.dark)
                  .copyWith(
                    systemNavigationBarColor: Colors.transparent,
                    systemNavigationBarIconBrightness: store.dark
                        ? Brightness.light
                        : Brightness.dark,
                  ),
          child: Island(child!, store.clocks, store: store),
        ),
        home: store.introduced ? Home(b: book, s: store) : Welcome(book, store),
      );
    },
  );
}
