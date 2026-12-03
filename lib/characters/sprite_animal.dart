import 'package:flutter/widgets.dart';

import 'animal.dart';

/// Gemini illyustratsiyasidan tayyorlangan personaj spraytlari
/// (`assets/images/animals/<to'plam>_<ifoda>.webp`, `tools/prepare_sprites.py`).
///
/// To'plam nomi: tur (`cow`) yoki tur + aksessuar (`cow_cowHat`). Har to'plamda
/// 4 ifoda: idle, blink, happy, sad. Faqat [available] dagi to'plamlar
/// ishlatiladi — qolganlari uchun kodda chizilgan personaj (fallback).
abstract final class AnimalArt {
  /// `false` — hamma joyda kodda chizilgan personajlar (testlar uchun).
  static bool useSprites = true;

  /// Diskda TO'LIQ (4 ifoda) mavjud to'plamlar. Yangi varaq qo'shilganda
  /// shu yerga yoziladi; `test/sprite_animal_test.dart` fayllarni tekshiradi.
  static const Set<String> available = {
    'cow',
    'pig',
    'sheep',
    'chicken',
    'chick',
    'duck',
    'rabbit',
    'cow_cowHat',
    'chick_chickBow',
    'pig_pigGlasses',
    'sheep_sheepScarf',
  };

  static String _accessoryKey(AnimalAccessory a) => switch (a) {
    AnimalAccessory.none => '',
    AnimalAccessory.cowHat => 'cowHat',
    AnimalAccessory.chickBow => 'chickBow',
    AnimalAccessory.pigGlasses => 'pigGlasses',
    AnimalAccessory.sheepScarf => 'sheepScarf',
  };

  /// Aksessuar shu turga tegishlimi (begona aksessuar e'tiborsiz qoladi).
  static bool _ownsAccessory(FarmAnimal kind, AnimalAccessory a) => switch (a) {
    AnimalAccessory.none => false,
    AnimalAccessory.cowHat => kind == FarmAnimal.cow,
    AnimalAccessory.chickBow => kind == FarmAnimal.chick,
    AnimalAccessory.pigGlasses => kind == FarmAnimal.pig,
    AnimalAccessory.sheepScarf => kind == FarmAnimal.sheep,
  };

  /// Berilgan kombinatsiya uchun sprayt to'plami nomi yoki `null`
  /// (sprayt yo'q — chizilgan personaj ishlatiladi). O'z aksessuari bor-u,
  /// uning spraytli varianti hali yo'q bo'lsa ham `null`: aksessuar
  /// yo'qolib qolmasin.
  static String? setFor(FarmAnimal kind, AnimalAccessory accessory) {
    if (!useSprites) return null;
    final base = kind.name;
    if (_ownsAccessory(kind, accessory)) {
      final key = '${base}_${_accessoryKey(accessory)}';
      return available.contains(key) ? key : null;
    }
    return available.contains(base) ? base : null;
  }

  static String assetPath(String set, AnimalExpression expression) =>
      'assets/images/animals/${set}_${expression.name}.webp';

  /// Barcha mavjud spraytlarni oldindan keshlaydi — birinchi pirpirashda
  /// rasm «miltillamasin».
  static Future<void> precacheAll(BuildContext context) async {
    if (!useSprites) return;
    await Future.wait([
      for (final set in available)
        for (final e in AnimalExpression.values)
          precacheImage(
            AssetImage(assetPath(set, e)),
            context,
          ).catchError((Object _) {}),
    ]);
  }
}

/// Sprayt personaj: [size] kenglik, balandlik tur nisbatidan
/// ([FarmAnimalGeometry.aspect]) — chizilgan personaj bilan bir xil quti,
/// shuning uchun joylashuv o'zgarmaydi. Rasm qutiga `contain`, past-markaz.
class SpriteAnimal extends StatelessWidget {
  const SpriteAnimal({
    super.key,
    required this.kind,
    required this.set,
    this.size = 60,
    this.expression = AnimalExpression.idle,
    this.fallback,
  });

  final FarmAnimal kind;

  /// [AnimalArt.setFor] qaytargan to'plam nomi.
  final String set;
  final double size;
  final AnimalExpression expression;

  /// Rasm yuklanmasa (buzuq/yo'q fayl) — chizilgan personaj.
  final Widget? fallback;

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      width: size,
      height: size * kind.aspect,
      child: Image.asset(
        AnimalArt.assetPath(set, expression),
        fit: BoxFit.contain,
        alignment: Alignment.bottomCenter,
        // Ifoda almashganda (pirpirash) eski kadr ushlab turiladi — miltillamaydi.
        gaplessPlayback: true,
        filterQuality: FilterQuality.medium,
        errorBuilder: (_, _, _) => fallback ?? const SizedBox.shrink(),
      ),
    );
  }
}
