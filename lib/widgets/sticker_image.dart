import 'package:flutter/material.dart';

import '../core/theme/tokens.dart';
import '../features/stickers/stickers.dart';
import 'icons.dart';

/// Bitta stiker. [collected] bo'lmasa — xira siluet (bola nima kutayotganini
/// ko'radi, lekin rangini emas). Rasm yo'q/buzuq bo'lsa — yulduzli nishon.
class StickerImage extends StatelessWidget {
  const StickerImage({
    super.key,
    required this.levelId,
    this.size = 72,
    this.collected = true,
  });

  final String levelId;
  final double size;
  final bool collected;

  /// Siluet: barcha ranglarni bitta yumshoq jigarrang-kulrangga tushiradi,
  /// alfa saqlanadi.
  static const _silhouette = ColorFilter.matrix(<double>[
    0, 0, 0, 0, 196, //
    0, 0, 0, 0, 186, //
    0, 0, 0, 0, 160, //
    0, 0, 0, .55, 0, //
  ]);

  @override
  Widget build(BuildContext context) {
    Widget image = Image.asset(
      Stickers.assetFor(levelId),
      width: size,
      height: size,
      fit: BoxFit.contain,
      filterQuality: FilterQuality.medium,
      errorBuilder: (_, _, _) => _Badge(size: size),
    );
    if (!collected) {
      image = ColorFiltered(colorFilter: _silhouette, child: image);
    }
    return SizedBox(width: size, height: size, child: image);
  }
}

class _Badge extends StatelessWidget {
  const _Badge({required this.size});

  final double size;

  @override
  Widget build(BuildContext context) {
    return Container(
      width: size,
      height: size,
      alignment: Alignment.center,
      decoration: BoxDecoration(
        color: FarmColors.cream,
        shape: BoxShape.circle,
        border: Border.all(color: FarmColors.cardBorder, width: 3),
      ),
      child: StarIcon(size: size * .5, filled: true),
    );
  }
}
