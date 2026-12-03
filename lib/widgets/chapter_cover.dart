import 'package:flutter/material.dart';

import '../core/theme/tokens.dart';

/// Bob muqovasi (Gemini illyustratsiyasi, `assets/images/chapters/`).
/// 16:9, yumaloq burchak, ferma uslubidagi jigarrang kontur.
class ChapterCover extends StatelessWidget {
  const ChapterCover({super.key, required this.chapter, this.radius = 14});

  /// Bob raqami (1..6).
  final int chapter;
  final double radius;

  static String assetFor(int chapter) =>
      'assets/images/chapters/chapter_${chapter.clamp(1, 6)}.webp';

  @override
  Widget build(BuildContext context) {
    return Container(
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(radius),
        border: Border.all(color: FarmColors.cardBorder, width: 2),
      ),
      child: ClipRRect(
        borderRadius: BorderRadius.circular(radius - 2),
        child: AspectRatio(
          aspectRatio: 16 / 9,
          child: Image.asset(
            assetFor(chapter),
            fit: BoxFit.cover,
            // Yo'q/buzuq fayl bo'lsa — yumshoq fon (crash yo'q).
            errorBuilder: (_, _, _) =>
                const ColoredBox(color: FarmColors.gameBg),
          ),
        ),
      ),
    );
  }
}
