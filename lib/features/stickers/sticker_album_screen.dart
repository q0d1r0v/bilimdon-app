import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../../core/audio/audio_service.dart';
import '../../core/persistence/progress_store.dart';
import '../../core/theme/tokens.dart';
import '../../l10n/app_localizations.dart';
import '../../scene/sky.dart';
import '../../widgets/chapter_cover.dart';
import '../../widgets/sticker_image.dart';
import '../map/chapter_banner.dart';
import 'stickers.dart';

/// Stiker albomi: 6 bob × 6 stiker. Olinganlari rangli (bosilsa sakraydi),
/// olinmaganlari siluet (bosilsa «bosqichni tugat» maslahati).
class StickerAlbumScreen extends StatelessWidget {
  const StickerAlbumScreen({super.key, required this.store});

  final ProgressStore store;

  static Future<void> open(BuildContext context, ProgressStore store) {
    AudioService.instance.play(Sfx.whoosh);
    return Navigator.of(context).push(
      MaterialPageRoute<void>(builder: (_) => StickerAlbumScreen(store: store)),
    );
  }

  @override
  Widget build(BuildContext context) {
    final l10n = AppLocalizations.of(context);
    return Scaffold(
      backgroundColor: FarmColors.gameBg,
      body: ListenableBuilder(
        listenable: store,
        builder: (context, _) => Column(
          children: [
            _header(context, l10n),
            Expanded(
              child: ListView.separated(
                padding: const EdgeInsets.fromLTRB(16, 16, 16, 28),
                itemCount: Stickers.chapters,
                separatorBuilder: (_, _) => const SizedBox(height: 14),
                itemBuilder: (context, i) =>
                    _ChapterPage(chapter: i + 1, store: store),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _header(BuildContext context, AppLocalizations l10n) {
    final count = Stickers.collectedCount(store);
    const shadow = [
      Shadow(
        color: Color.fromRGBO(16, 58, 108, .55),
        offset: Offset(0, 1.5),
        blurRadius: 3,
      ),
    ];
    return Container(
      width: double.infinity,
      decoration: farmSkyArt(),
      child: SafeArea(
        bottom: false,
        child: Padding(
          padding: const EdgeInsets.fromLTRB(8, 8, 20, 18),
          child: Row(
            children: [
              IconButton(
                key: const ValueKey('albumBack'),
                onPressed: () {
                  AudioService.instance.play(Sfx.tap);
                  Navigator.of(context).maybePop();
                },
                icon: const Icon(
                  Icons.arrow_back_rounded,
                  color: Colors.white,
                  size: 28,
                  shadows: shadow,
                ),
              ),
              const SizedBox(width: 4),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      l10n.stickerAlbumTitle,
                      style: const TextStyle(
                        fontSize: 24,
                        fontWeight: FontWeight.w800,
                        color: Colors.white,
                        shadows: shadow,
                      ),
                    ),
                    Text(
                      l10n.stickerAlbumProgress(count, Stickers.total),
                      style: const TextStyle(
                        fontSize: 13.5,
                        fontWeight: FontWeight.w700,
                        color: Colors.white,
                        shadows: shadow,
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _ChapterPage extends StatelessWidget {
  const _ChapterPage({required this.chapter, required this.store});

  final int chapter;
  final ProgressStore store;

  @override
  Widget build(BuildContext context) {
    final l10n = AppLocalizations.of(context);
    final (name, _) = chapterNames(l10n, chapter);
    final ids = Stickers.idsOf(chapter);
    final got = ids.where((id) => Stickers.isCollected(store, id)).length;
    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: FarmColors.cardBorder, width: 3),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Row(
            children: [
              SizedBox(
                width: 56,
                child: ChapterCover(chapter: chapter, radius: 8),
              ),
              const SizedBox(width: 10),
              Expanded(
                child: Text(
                  l10n.chapterTitle(chapter, name),
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: const TextStyle(
                    fontSize: 13,
                    fontWeight: FontWeight.w800,
                    letterSpacing: .8,
                    color: FarmColors.inkDark,
                  ),
                ),
              ),
              Text(
                '$got/${Stickers.perChapter}',
                style: const TextStyle(
                  fontSize: 13,
                  fontWeight: FontWeight.w800,
                  color: FarmColors.coinText,
                ),
              ),
            ],
          ),
          const SizedBox(height: 10),
          GridView.count(
            crossAxisCount: 3,
            shrinkWrap: true,
            physics: const NeverScrollableScrollPhysics(),
            mainAxisSpacing: 8,
            crossAxisSpacing: 8,
            children: [
              for (final id in ids)
                _StickerSlot(
                  key: ValueKey('sticker_$id'),
                  levelId: id,
                  collected: Stickers.isCollected(store, id),
                ),
            ],
          ),
        ],
      ),
    );
  }
}

/// Bosilganda: olingan stiker «boing» qilib sakraydi, olinmagani silkinadi.
class _StickerSlot extends StatefulWidget {
  const _StickerSlot({
    super.key,
    required this.levelId,
    required this.collected,
  });

  final String levelId;
  final bool collected;

  @override
  State<_StickerSlot> createState() => _StickerSlotState();
}

class _StickerSlotState extends State<_StickerSlot>
    with SingleTickerProviderStateMixin {
  late final AnimationController _c = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 420),
  );

  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  void _tap() {
    if (widget.collected) {
      AudioService.instance.play(Sfx.pop);
    } else {
      AudioService.instance.play(Sfx.thunk);
      ScaffoldMessenger.of(context)
        ..hideCurrentSnackBar()
        ..showSnackBar(
          SnackBar(
            content: Text(AppLocalizations.of(context).stickerLockedHint),
            duration: const Duration(milliseconds: 1400),
            behavior: SnackBarBehavior.floating,
          ),
        );
    }
    _c.forward(from: 0);
  }

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      behavior: HitTestBehavior.opaque,
      onTap: _tap,
      child: Container(
        decoration: BoxDecoration(
          color: widget.collected ? FarmColors.cream : FarmColors.gameBg,
          borderRadius: BorderRadius.circular(16),
          border: Border.all(
            color: widget.collected ? FarmColors.yellow : FarmColors.cardBorder,
            width: 2,
          ),
        ),
        padding: const EdgeInsets.all(6),
        child: AnimatedBuilder(
          animation: _c,
          builder: (context, child) {
            final t = _c.value;
            final damp = 1 - t;
            if (widget.collected) {
              final s = 1 + .22 * math.sin(t * math.pi * 2) * damp;
              return Transform.scale(scale: s, child: child);
            }
            final dx = 6 * math.sin(t * math.pi * 6) * damp;
            return Transform.translate(offset: Offset(dx, 0), child: child);
          },
          child: LayoutBuilder(
            builder: (context, c) => StickerImage(
              levelId: widget.levelId,
              size: c.biggest.shortestSide,
              collected: widget.collected,
            ),
          ),
        ),
      ),
    );
  }
}
