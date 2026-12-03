import 'package:flutter/material.dart';

/// Xaritadagi bob seksiyasining rasmli o'tloq foni (Gemini,
/// `assets/images/map/ground_<bob>.webp`). Markaz ochiq — yo'lak va tugunlar
/// ustiga chiziladi; mavzuli detallar faqat chetlarda.
///
/// [fadeTop] — eng tepadagi seksiyada rasm yuqori cheti osmonga (va ostidagi
/// tepaliklarga) silliq o'tadi. Rasm yuklanmasa hech narsa chizilmaydi —
/// ostidagi kodda chizilgan tepaliklar ko'rinib qoladi.
class ChapterGround extends StatelessWidget {
  const ChapterGround({
    super.key,
    required this.chapter,
    this.fadeTop = false,
    this.fadeExtent = .14,
  });

  final int chapter;
  final bool fadeTop;

  /// Yuqori o'tish balandligi (rasm balandligiga nisbatan).
  final double fadeExtent;

  static String assetFor(int chapter) =>
      'assets/images/map/ground_$chapter.webp';

  @override
  Widget build(BuildContext context) {
    final image = Image.asset(
      assetFor(chapter),
      fit: BoxFit.cover,
      alignment: Alignment.center,
      filterQuality: FilterQuality.medium,
      gaplessPlayback: true,
      errorBuilder: (_, _, _) => const SizedBox.shrink(),
    );
    if (!fadeTop) return image;
    return ShaderMask(
      blendMode: BlendMode.dstIn,
      shaderCallback: (rect) => LinearGradient(
        begin: Alignment.topCenter,
        end: Alignment.bottomCenter,
        colors: const [Color(0x00000000), Color(0xFF000000)],
        stops: [0, fadeExtent],
      ).createShader(rect),
      child: image,
    );
  }
}
