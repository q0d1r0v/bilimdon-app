import 'package:flutter/material.dart';

import '../../content/models.dart';
import '../../core/theme/tokens.dart';
import '../../l10n/app_localizations.dart';
import 'prompt_text.dart';
import 'visual_hint_row.dart';

/// Savol kartasi (DESIGN_SPEC «Ekran 2»): oq, 3px #F0DDB4 jant, radius 24,
/// padding 18/16/16, yumshoq soya. Ichida: teg-pill, 36px savol matni va
/// (bo‘lsa) vizual hint-qator. [key] savol almashganda yangilanishi kerak —
/// shunda hint-qator pop-in animatsiyasi qayta boshlanadi.
class QuestionCard extends StatelessWidget {
  const QuestionCard({
    super.key,
    required this.question,
    this.hintPulseTick = 0,
  });

  final Question question;

  /// 2-urinish hintida oshiriladi — hayvonlar «birga sanaymiz» pulsi.
  final int hintPulseTick;

  static String _tagFor(QuestionType type, AppLocalizations l10n) =>
      switch (type) {
        QuestionType.counting => l10n.tagCounting,
        QuestionType.addition => l10n.tagAddition,
        QuestionType.subtraction => l10n.tagSubtraction,
        QuestionType.shapes => l10n.tagShapes,
        QuestionType.sequence => l10n.tagSequence,
        QuestionType.comparison => l10n.tagComparison,
        QuestionType.multiplication => l10n.tagMultiplication,
      };

  @override
  Widget build(BuildContext context) {
    final l10n = AppLocalizations.of(context);
    final visual = question.visual;
    final hasVisual = visual != null && visual.kind != VisualKind.none;
    return Container(
      margin: const EdgeInsets.fromLTRB(16, 58, 16, 12),
      padding: const EdgeInsets.fromLTRB(16, 18, 16, 16),
      // Pergament karta: iliq krem gradient, oltin-jigarrang jant.
      decoration: BoxDecoration(
        gradient: const LinearGradient(
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
          colors: [Color(0xFFFFFEF8), Color(0xFFFFF3D9)],
        ),
        border: Border.all(color: const Color(0xFFE5BE7A), width: 4),
        borderRadius: BorderRadius.circular(FarmRadius.card),
        boxShadow: const [
          BoxShadow(
            color: Color.fromRGBO(110, 70, 20, .22),
            offset: Offset(0, 6),
            blurRadius: 16,
          ),
        ],
      ),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          // Mavzu tegi — kichik yog'och taxtachada (Gemini rasmi).
          SizedBox(
            height: 30,
            child: Stack(
              alignment: Alignment.center,
              children: [
                Positioned.fill(
                  child: Image.asset(
                    'assets/images/ui/plank_small.webp',
                    fit: BoxFit.fill,
                    errorBuilder: (_, _, _) => DecoratedBox(
                      decoration: BoxDecoration(
                        color: FarmColors.brown,
                        borderRadius: BorderRadius.circular(FarmRadius.pill),
                      ),
                    ),
                  ),
                ),
                Padding(
                  padding: const EdgeInsets.fromLTRB(18, 0, 18, 2),
                  child: Text(
                    _tagFor(question.type, l10n),
                    style: const TextStyle(
                      fontSize: 11,
                      fontWeight: FontWeight.w800,
                      letterSpacing: 1.6,
                      color: Colors.white,
                      shadows: [
                        Shadow(
                          color: Color(0xCC5A3410),
                          offset: Offset(0, 1),
                          blurRadius: 1.5,
                        ),
                      ],
                    ),
                  ),
                ),
              ],
            ),
          ),
          const SizedBox(height: 12),
          Text(
            promptFor(question, l10n),
            textAlign: TextAlign.center,
            style: const TextStyle(
              fontSize: 36,
              fontWeight: FontWeight.w700,
              color: FarmColors.inkDark,
              height: 1.1,
            ),
          ),
          if (hasVisual) ...[
            const SizedBox(height: 12),
            VisualHintRow(visual: visual, pulseTick: hintPulseTick),
          ],
        ],
      ),
    );
  }
}
