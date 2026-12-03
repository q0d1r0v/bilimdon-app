import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:math_farm/characters/animal.dart';
import 'package:math_farm/characters/cow.dart';
import 'package:math_farm/characters/sprite_animal.dart';

void main() {
  tearDown(() => AnimalArt.useSprites = true);

  test('every declared sprite set has all four expression files', () {
    for (final set in AnimalArt.available) {
      for (final e in AnimalExpression.values) {
        final file = File(AnimalArt.assetPath(set, e));
        expect(file.existsSync(), isTrue, reason: file.path);
        expect(file.lengthSync(), greaterThan(1000), reason: file.path);
      }
    }
  });

  test('sprite set names are a species or species_ownAccessory', () {
    final species = FarmAnimal.values.map((k) => k.name).toSet();
    const own = {
      'cow_cowHat',
      'chick_chickBow',
      'pig_pigGlasses',
      'sheep_sheepScarf',
    };
    for (final set in AnimalArt.available) {
      expect(species.contains(set) || own.contains(set), isTrue, reason: set);
    }
  });

  group('AnimalArt.setFor', () {
    test('species with sprites → sprite set; foreign accessory ignored', () {
      for (final kind in FarmAnimal.values) {
        final expected =
            AnimalArt.available.contains(kind.name) ? kind.name : null;
        expect(AnimalArt.setFor(kind, AnimalAccessory.none), expected);
      }
      if (AnimalArt.available.contains('cow')) {
        expect(AnimalArt.setFor(FarmAnimal.cow, AnimalAccessory.pigGlasses),
            'cow');
      }
    });

    test('own accessory without its sprite set → painted (null)', () {
      for (final (kind, acc, key) in [
        (FarmAnimal.cow, AnimalAccessory.cowHat, 'cow_cowHat'),
        (FarmAnimal.pig, AnimalAccessory.pigGlasses, 'pig_pigGlasses'),
        (FarmAnimal.sheep, AnimalAccessory.sheepScarf, 'sheep_sheepScarf'),
        (FarmAnimal.chick, AnimalAccessory.chickBow, 'chick_chickBow'),
      ]) {
        expect(
          AnimalArt.setFor(kind, acc),
          AnimalArt.available.contains(key) ? key : null,
        );
      }
    });

    test('useSprites=false always paints', () {
      AnimalArt.useSprites = false;
      for (final kind in FarmAnimal.values) {
        expect(AnimalArt.setFor(kind, AnimalAccessory.none), isNull);
      }
    });
  });

  group('buildAnimal with sprites', () {
    test('cow builds a SpriteAnimal with a painted fallback', () {
      final w = buildAnimal(
        FarmAnimal.cow,
        size: 80,
        expression: AnimalExpression.sad,
      );
      expect(w, isA<SpriteAnimal>());
      final s = w as SpriteAnimal;
      expect(s.size, 80);
      expect(s.expression, AnimalExpression.sad);
      expect(s.fallback, isA<CowWidget>());
    });

    test('faded/mirrored wrap the sprite', () {
      final w = buildAnimal(FarmAnimal.cow, faded: true, mirrored: true);
      final flip = (w as Opacity).child as Transform;
      expect(flip.child, isA<SpriteAnimal>());
    });

    testWidgets('sprite box = size x aspect for every species',
        (tester) async {
      for (final kind in FarmAnimal.values) {
        final w = buildAnimal(kind, size: 120);
        await tester.pumpWidget(
          MaterialApp(home: Scaffold(body: Center(child: w))),
        );
        await tester.pump();
        expect(tester.takeException(), isNull);
        final size = tester.getSize(find.byWidget(w));
        expect(size.width, moreOrLessEquals(120));
        expect(size.height, moreOrLessEquals(120 * kind.aspect));
      }
    });

    testWidgets('every expression renders without errors', (tester) async {
      for (final set in AnimalArt.available) {
        for (final e in AnimalExpression.values) {
          await tester.pumpWidget(
            MaterialApp(
              home: SpriteAnimal(
                kind: FarmAnimal.values.firstWhere(
                  (k) => set.startsWith(k.name),
                ),
                set: set,
                expression: e,
              ),
            ),
          );
          await tester.pump();
          expect(tester.takeException(), isNull);
        }
      }
    });
  });
}
