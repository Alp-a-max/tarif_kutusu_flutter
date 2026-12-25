import 'package:integration_test/integration_test.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:tarif_kutusu_flutter/main.dart';
import 'package:tarif_kutusu_flutter/models.dart';
import 'package:tarif_kutusu_flutter/store.dart';

void main() {
  IntegrationTestWidgetsFlutterBinding.ensureInitialized();
  testWidgets(
    'Android end-to-end: pantry, recipe, edit, cook, compare, profile and persistence',
    (tester) async {
      final book = await Book.load();
      final prefs = await SharedPreferences.getInstance();
      // Save and restore any existing migrated user state around this test.
      const clocks = 'tarifkutusu.clocks.v1';
      final oldTimers = prefs.getString(clocks);
      await prefs.remove(clocks);
      final old = prefs.getString('tarifkutusu.v1');
      await prefs.remove('tarifkutusu.v1');
      final wasIntroduced = prefs.getBool('tarifkutusu.welcome');
      await prefs.remove('tarifkutusu.welcome');
      final store = AppStore(prefs);
      Future<void> tap(Finder finder) async {
        await tester.pumpAndSettle();
        if (finder.evaluate().isNotEmpty) {
          await Scrollable.ensureVisible(
            tester.element(finder),
            alignment: 0.45,
          );
          await tester.pumpAndSettle();
        }
        await tester.tap(finder);
      }

      try {
        await tester.pumpWidget(TarifApp(book: book, store: store));
        await tester.pumpAndSettle();
        await tap(find.text('Koyu'));
        await tap(find.text('Devam et'));
        await tap(find.text('Devam et'));
        await tap(find.text('Kahvaltı'));
        await tap(find.text('Devam et'));
        await tap(find.text('Menemen'));
        await tap(find.text('Keşfetmeye başla'));
        await tester.pumpAndSettle();
        expect(store.dark, isTrue);
        expect(store.tastes, contains('Kahvaltı'));
        await tap(find.text('Mutfağım').last);
        await tester.pumpAndSettle();
        for (final food in ['Patlıcan', 'Domates', 'Soğan']) {
          await tap(find.text(food));
          await tester.pumpAndSettle();
        }
        expect(store.tasks, contains('pantry-basics'));
        await tester.scrollUntilVisible(
          find.text('Fırında patlıcan ve domates'),
          200,
          scrollable: find.byType(Scrollable).first,
        );
        await tester.pumpAndSettle();
        await tap(find.text('Fırında patlıcan ve domates'));
        await tester.pumpAndSettle();
        await tap(find.text('6 fotoğraf'));
        await tester.pumpAndSettle();
        await tester.fling(
          find.byType(PageView).last,
          const Offset(-250, 0),
          700,
        );
        await tester.pumpAndSettle();
        expect(find.text('2 / 6'), findsOneWidget);
        await tap(find.bySemanticsLabel('Albümü kapat'));
        await tester.pumpAndSettle();
        await tester.scrollUntilVisible(
          find.text('Favori'),
          180,
          scrollable: find.byType(Scrollable).first,
        );
        await tester.pumpAndSettle();
        await tap(find.text('Favori'));
        await tester.pumpAndSettle();
        await tap(find.text('Tarifi düzenle'));
        await tester.pumpAndSettle();
        await tap(find.bySemanticsLabel('Porsiyon artır'));
        await tester.pumpAndSettle();
        expect(store.edit(book.get('sebze')).servings, 4);
        await tap(find.text('Malzemeleri 4 porsiyona ölçekle'));
        await tester.pumpAndSettle();
        expect(store.edit(book.get('sebze')).grams['Eggplant'], 533);
        await tester.binding.handlePopRoute();
        await tester.pumpAndSettle();
        await tester.scrollUntilVisible(
          find.text('Pişirmeye başla'),
          -180,
          scrollable: find.byType(Scrollable).first,
        );
        await tester.pumpAndSettle();
        await tap(find.text('Pişirmeye başla'));
        await tester.pumpAndSettle();
        for (var i = 0; i < 2; i++) {
          await tap(find.text('Sonraki adım'));
          await tester.pumpAndSettle();
        }
        expect(store.sessions['sebze']['step'], 2);
        await tester.scrollUntilVisible(
          find.byTooltip('Zamanlayıcıyı başlat'),
          180,
          scrollable: find.byType(Scrollable).first,
        );
        await tap(find.byTooltip('Zamanlayıcıyı başlat'));
        await tester.pump(const Duration(seconds: 2));
        expect(find.byType(Oven), findsWidgets);
        await tester.pump(const Duration(milliseconds: 600));
        await tester.tap(find.byTooltip('Zamanlayıcıyı duraklat'));
        await tester.pumpAndSettle();
        await tap(find.text('Tarifi tamamla'));
        await tester.pumpAndSettle();
        expect(store.tasks, contains('cook-from-pantry'));
        expect(store.tried, contains('sebze'));
        expect(store.sessions, isEmpty);
        await tester.binding.handlePopRoute();
        await tester.pumpAndSettle();
        await tap(find.text('Karşılaştır').last);
        await tester.pumpAndSettle();
        await tester.scrollUntilVisible(
          find.text('1 porsiyon'),
          160,
          scrollable: find.byType(Scrollable).first,
        );
        await tap(find.text('1 porsiyon'));
        await tester.pumpAndSettle();
        await tap(find.text('Tariflerin yerini değiştir'));
        await tester.pumpAndSettle();
        await tap(find.text('Keşfet').last);
        await tester.pumpAndSettle();
        await tap(find.text('Profilim'));
        await tester.pumpAndSettle();
        await tap(find.text('Kartımı düzenle'));
        await tester.pumpAndSettle();
        await tester.enterText(find.byType(TextField), 'Test Aşçısı');
        FocusManager.instance.primaryFocus?.unfocus();
        await tap(find.text('Sumak'));
        await tester.pumpAndSettle();
        await tap(find.text('Kartı kaydet'));
        await tester.pumpAndSettle();
        expect(store.name, 'Test Aşçısı');
        expect(store.seal, 'Tomato');
        await tap(find.text('Tercihlerim'));
        await tester.pumpAndSettle();
        await tap(find.text('Adım metnini büyük göster'));
        await tester.pumpAndSettle();
        await store.flush();
        await prefs.reload();
        final restored = AppStore(prefs);
        expect(restored.name, 'Test Aşçısı');
        expect(restored.largeText, isTrue);
        expect(restored.favorites, contains('sebze'));
        expect(
          restored.badges,
          containsAll([
            'first-task',
            'two-tasks',
            'first-favorite',
            'first-recipe',
          ]),
        );
        expect(tester.takeException(), isNull);
      } finally {
        if (wasIntroduced == null) {
          await prefs.remove('tarifkutusu.welcome');
        } else {
          await prefs.setBool('tarifkutusu.welcome', wasIntroduced);
        }
        await tester.pumpWidget(const SizedBox.shrink());
        store.dispose();
        if (oldTimers == null) {
          await prefs.remove(clocks);
        } else {
          await prefs.setString(clocks, oldTimers);
        }
        await store.flush();
        if (old == null) {
          await prefs.remove('tarifkutusu.v1');
        } else {
          await prefs.setString('tarifkutusu.v1', old);
        }
      }
    },
  );
}
