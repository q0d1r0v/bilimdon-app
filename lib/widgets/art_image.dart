import 'package:flutter/material.dart';

/// Gemini'da chizilgan UI rasmi (`assets/images/ui/<name>.webp`) —
/// [size]×[size] kvadratga sig'diriladi. Rasm yuklanmasa [fallback]
/// (kodda chizilgan eski ko'rinish) chiqadi.
class ArtImage extends StatelessWidget {
  const ArtImage(this.name, {super.key, required this.size, this.fallback});

  final String name;
  final double size;
  final WidgetBuilder? fallback;

  static String pathFor(String name) => 'assets/images/ui/$name.webp';

  /// Testlar kodda chizilgan zaxirani tekshirishi uchun o'chiriladi
  /// (`AnimalArt.useSprites` kabi).
  static bool enabled = true;

  @override
  Widget build(BuildContext context) {
    // O'chirilgan: eski chizilgan widget aynan o'z o'lchamida.
    if (!enabled && fallback != null) return fallback!(context);
    return SizedBox(
      width: size,
      height: size,
      child: Image.asset(
        pathFor(name),
        fit: BoxFit.contain,
        filterQuality: FilterQuality.medium,
        gaplessPlayback: true,
        errorBuilder: (context, _, _) => fallback == null
            ? const SizedBox.shrink()
            : FittedBox(fit: BoxFit.scaleDown, child: fallback!(context)),
      ),
    );
  }
}

/// Bo'sh (olinmagan) holat: kulrang va xira — yulduz/yurak uchun.
Widget artFaded(Widget child) => Opacity(
  opacity: .45,
  child: ColorFiltered(
    colorFilter: const ColorFilter.matrix([
      .3, .55, .15, 0, 20, //
      .3, .55, .15, 0, 20,
      .3, .55, .15, 0, 20,
      0, 0, 0, 1, 0,
    ]),
    child: child,
  ),
);
