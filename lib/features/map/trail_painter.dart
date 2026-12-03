import 'package:flutter/material.dart';

import '../../core/utils/dotted_path_painter.dart';

/// Xaritadagi tuproq yo'lak: [DottedPathPainter.pathFor] egri chizig'i
/// bo'ylab qalin, yumshoq qumrang so'qmoq (rasmli o'tloq ustida, tugunlar
/// ostida). [connectAbove] — yo'lak seksiyaning yuqori chetidan oshib,
/// tepadagi bobning 1-tuguniga (dizayn y = 441 − 500) ulanadi.
class TrailPainter extends CustomPainter {
  const TrailPainter({this.connectAbove = false});

  final bool connectAbove;

  static const _edge = Color(0xFFC59A5E);
  static const _fill = Color(0xFFEAD3A2);
  static const _shine = Color(0xFFF4E5C2);

  @override
  void paint(Canvas canvas, Size size) {
    final sx = size.width / 390;
    final sy = size.height / 500;
    final path = Path.from(DottedPathPainter.pathFor(size));
    if (connectAbove) {
      path
        ..moveTo(261 * sx, 40 * sy)
        ..cubicTo(300 * sx, 0, 40 * sx, -10 * sy, 71 * sx, -59 * sy);
    }
    Paint stroke(Color c, double w) => Paint()
      ..color = c
      ..style = PaintingStyle.stroke
      ..strokeWidth = w * sx
      ..strokeCap = StrokeCap.round
      ..strokeJoin = StrokeJoin.round;
    canvas
      ..drawPath(path, stroke(_edge, 30))
      ..drawPath(path, stroke(_fill, 24))
      ..drawPath(path, stroke(_shine, 8));
  }

  @override
  bool shouldRepaint(TrailPainter old) => old.connectAbove != connectAbove;
}
