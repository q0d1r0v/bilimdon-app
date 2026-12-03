import '../../core/persistence/progress_store.dart';

/// Mukofot stikerlari: har darajaga BITTA stiker (6 bob × 6 daraja = 36).
/// Daraja birinchi marta yulduz bilan tugatilganda stiker olinadi — alohida
/// saqlash shart emas, holat `ProgressStore.starsFor` dan kelib chiqadi.
abstract final class Stickers {
  static const int chapters = 6;
  static const int perChapter = 6;
  static const int total = chapters * perChapter;

  /// Bob bo'yicha tartiblangan daraja idlari: '1-1' .. '6-6'.
  static List<String> idsOf(int chapter) => [
    for (var i = 1; i <= perChapter; i++) '$chapter-$i',
  ];

  static final List<String> all = [
    for (var ch = 1; ch <= chapters; ch++) ...idsOf(ch),
  ];

  /// `assets/images/stickers/s_1_1.webp` (Gemini, `tools/prepare_stickers.py`).
  static String assetFor(String levelId) =>
      'assets/images/stickers/s_${levelId.replaceAll('-', '_')}.webp';

  static bool isCollected(ProgressStore store, String levelId) =>
      store.starsFor(levelId) > 0;

  static int collectedCount(ProgressStore store) =>
      all.where((id) => isCollected(store, id)).length;
}
