import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'package:math_farm/core/audio/audio_service.dart';
import 'package:math_farm/core/persistence/progress_store.dart';
import 'package:math_farm/features/game/finish_overlay.dart';
import 'package:math_farm/features/profile/profile_screen.dart';
import 'package:math_farm/features/stickers/sticker_album_screen.dart';
import 'package:math_farm/features/stickers/stickers.dart';
import 'package:math_farm/l10n/app_localizations.dart';
import 'package:math_farm/l10n/app_localizations_uz.dart';
import 'package:math_farm/widgets/sticker_image.dart';

void mockAudioChannels(TestDefaultBinaryMessenger messenger) {
  final channels = <String>[
    'xyz.luan/audioplayers',
    'xyz.luan/audioplayers.global',
    'xyz.luan/audioplayers.global/events',
    'xyz.luan/audioplayers/events/bgm',
    for (var i = 0; i < 4; i++) 'xyz.luan/audioplayers/events/sfx$i',
  ];
  for (final name in channels) {
    messenger.setMockMethodCallHandler(
      MethodChannel(name),
      (call) async => null,
    );
  }
}

Widget wrap(Widget child) => MaterialApp(
      localizationsDelegates: AppLocalizations.localizationsDelegates,
      supportedLocales: AppLocalizations.supportedLocales,
      locale: const Locale('uz'),
      home: child,
    );

Future<ProgressStore> storeWith(Map<String, int> stars) async {
  SharedPreferences.setMockInitialValues({});
  final store = await ProgressStore.load();
  for (final e in stars.entries) {
    await store.commitLevelResult(
      levelId: e.key,
      stars: e.value,
      coinsEarned: 0,
      skills: const {},
    );
  }
  return store;
}

void main() {
  final binding = TestWidgetsFlutterBinding.ensureInitialized();
  final uz = AppLocalizationsUz();

  setUp(() {
    mockAudioChannels(binding.defaultBinaryMessenger);
    AudioService.instance
      ..soundOn = false
      ..musicOn = false;
  });

  group('Stickers model', () {
    test('36 unique level ids, 6 per chapter, in order', () {
      expect(Stickers.all.length, 36);
      expect(Stickers.all.toSet().length, 36);
      expect(Stickers.all.first, '1-1');
      expect(Stickers.all.last, '6-6');
      expect(Stickers.idsOf(3), ['3-1', '3-2', '3-3', '3-4', '3-5', '3-6']);
    });

    test('every sticker image exists on disk', () {
      for (final id in Stickers.all) {
        expect(File(Stickers.assetFor(id)).existsSync(), isTrue, reason: id);
      }
    });

    test('asset path uses underscores', () {
      expect(Stickers.assetFor('2-5'), 'assets/images/stickers/s_2_5.webp');
    });

    test('collected = level has at least one star', () async {
      final store = await storeWith({'1-1': 2, '1-2': 0});
      expect(Stickers.isCollected(store, '1-1'), isTrue);
      expect(Stickers.isCollected(store, '1-2'), isFalse);
      expect(Stickers.collectedCount(store), 1);
    });
  });

  testWidgets('album shows progress and every slot, no overflow on 320px',
      (tester) async {
    tester.view.physicalSize = const Size(640, 1136);
    tester.view.devicePixelRatio = 2;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);

    final store = await storeWith({'1-1': 3, '1-2': 1});
    await tester.pumpWidget(wrap(StickerAlbumScreen(store: store)));
    await tester.pump();

    expect(find.text(uz.stickerAlbumTitle), findsOneWidget);
    expect(find.text(uz.stickerAlbumProgress(2, 36)), findsOneWidget);
    expect(find.byKey(const ValueKey('sticker_1-1')), findsOneWidget);
    final first = tester.widget<StickerImage>(
      find.descendant(
        of: find.byKey(const ValueKey('sticker_1-1')),
        matching: find.byType(StickerImage),
      ),
    );
    expect(first.collected, isTrue);
    final locked = tester.widget<StickerImage>(
      find.descendant(
        of: find.byKey(const ValueKey('sticker_1-3')),
        matching: find.byType(StickerImage),
      ),
    );
    expect(locked.collected, isFalse);

    // Olinmagan stikerga bosish — maslahat chiqadi.
    await tester.tap(find.byKey(const ValueKey('sticker_1-3')));
    await tester.pump();
    expect(find.text(uz.stickerLockedHint), findsOneWidget);
    await tester.pump(const Duration(seconds: 2));
    expect(tester.takeException(), isNull);
  });

  testWidgets('profile album card opens the album', (tester) async {
    final store = await storeWith({'1-1': 3});
    await tester.pumpWidget(wrap(Scaffold(body: ProfileScreen(store: store))));
    await tester.pump();
    final card = find.byKey(const ValueKey('albumCard'));
    await tester.scrollUntilVisible(card, 200);
    expect(find.text(uz.stickerAlbumProgress(1, 36)), findsOneWidget);
    await tester.tap(card);
    await tester.pumpAndSettle();
    expect(find.byType(StickerAlbumScreen), findsOneWidget);
    await tester.tap(find.byKey(const ValueKey('albumBack')));
    await tester.pumpAndSettle();
    expect(find.byType(StickerAlbumScreen), findsNothing);
    expect(tester.takeException(), isNull);
  });

  group('FinishOverlay sticker reveal', () {
    Widget overlay({String? sticker}) => wrap(
          Scaffold(
            body: Stack(
              children: [
                FinishOverlay(
                  stars: 3,
                  totalReward: 30,
                  levelNumber: 1,
                  newStickerId: sticker,
                  onPlayAgain: () {},
                  onContinue: () {},
                ),
              ],
            ),
          ),
        );

    testWidgets('new sticker pops in after the stars', (tester) async {
      await tester.pumpWidget(overlay(sticker: '1-1'));
      expect(find.text(uz.stickerNew), findsOneWidget); // joy band
      final hidden = tester.widget<Opacity>(
        find
            .ancestor(
              of: find.byKey(const ValueKey('newSticker')),
              matching: find.byType(Opacity),
            )
            .first,
      );
      expect(hidden.opacity, 0);
      await tester.pump(const Duration(milliseconds: 350 * 3 + 500));
      await tester.pump(const Duration(milliseconds: 500));
      final shown = tester.widget<Opacity>(
        find
            .ancestor(
              of: find.byKey(const ValueKey('newSticker')),
              matching: find.byType(Opacity),
            )
            .first,
      );
      expect(shown.opacity, 1);
      expect(tester.takeException(), isNull);
    });

    testWidgets('no sticker row when it was already collected',
        (tester) async {
      await tester.pumpWidget(overlay());
      await tester.pump(const Duration(seconds: 3));
      expect(find.text(uz.stickerNew), findsNothing);
      expect(tester.takeException(), isNull);
    });
  });
}
