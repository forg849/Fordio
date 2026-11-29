import random

from PyQt6 import QtCore, QtGui, QtWidgets

from .library import Track


class VisualizerBars(QtWidgets.QWidget):
    """Декоративный сегментный эквалайзер без анализа аудиопотока."""

    def __init__(self, bars: int = 24, segments: int = 10, parent=None):
        super().__init__(parent)
        self.bars_count = max(4, bars)
        self.segments = max(3, segments)

        self.levels = [0.0 for _ in range(self.bars_count)]
        self.targets = [0.0 for _ in range(self.bars_count)]

        self._playing = False
        self._active_color = QtGui.QColor("#8cb8f8")
        self._inactive_color = QtGui.QColor("#2b3545")
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.setMinimumHeight(66)
        self.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Expanding,
            QtWidgets.QSizePolicy.Policy.Fixed,
        )

    def set_playing(self, playing: bool):
        self._playing = bool(playing)
        if not self._playing:
            self.targets = [0.0 for _ in range(self.bars_count)]

    def set_colors(self, active: str, inactive: str):
        self._active_color = QtGui.QColor(active)
        self._inactive_color = QtGui.QColor(inactive)
        self.update()

    def tick(self):
        if self._playing:
            for i in range(self.bars_count):
                if random.random() < 0.18 or abs(self.levels[i] - self.targets[i]) < 0.02:
                    self.targets[i] = random.uniform(0.12, 1.0)
                self.levels[i] += (self.targets[i] - self.levels[i]) * 0.35
        else:
            for i in range(self.bars_count):
                self.levels[i] += (0.0 - self.levels[i]) * 0.18
                if self.levels[i] < 0.002:
                    self.levels[i] = 0.0

        self.update()

    def paintEvent(self, event):
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)

        w = self.width()
        h = self.height()
        n = self.bars_count
        segs = self.segments
        if n <= 0 or w <= 0 or h <= 0:
            p.end()
            return

        gap = 4.0
        bar_w = (w - gap * (n - 1)) / n
        if bar_w <= 0:
            bar_w = 1.0

        seg_gap = 3.0
        seg_h = (h - seg_gap * (segs - 1)) / segs
        if seg_h <= 0:
            seg_h = 1.0

        active_colors = [
            self._active_color.lighter(100 + int(30 * s / max(1, segs - 1)))
            for s in range(segs)
        ]
        p.setPen(QtCore.Qt.PenStyle.NoPen)

        for i, level in enumerate(self.levels):
            level = max(0.0, min(1.0, level))
            lit = int(round(level * segs))
            x = i * (bar_w + gap)

            for s in range(segs):
                y = h - (s + 1) * seg_h - s * seg_gap
                rect = QtCore.QRectF(x, y, bar_w, seg_h)

                if s < lit:
                    p.setBrush(active_colors[s])
                else:
                    p.setBrush(self._inactive_color)

                p.drawRoundedRect(rect, 2.0, 2.0)

        p.end()


class HoverButton(QtWidgets.QToolButton):
    """A compact control with an animated hover shadow."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        self._shadow = QtWidgets.QGraphicsDropShadowEffect(self)
        self._shadow.setBlurRadius(0)
        self._shadow.setOffset(0, 0)
        self._hover_color = QtGui.QColor("#8cb8f8")
        self._shadow.setColor(QtGui.QColor(0, 0, 0, 0))
        self.setGraphicsEffect(self._shadow)
        self._hover_animation = QtCore.QParallelAnimationGroup(self)
        self._shadow_blur = QtCore.QPropertyAnimation(self._shadow, b"blurRadius")
        self._shadow_blur.setDuration(190)
        self._shadow_blur.setEasingCurve(QtCore.QEasingCurve.Type.OutCubic)
        self._shadow_offset = QtCore.QPropertyAnimation(self._shadow, b"offset")
        self._shadow_offset.setDuration(190)
        self._shadow_offset.setEasingCurve(QtCore.QEasingCurve.Type.OutCubic)
        self._shadow_color = QtCore.QPropertyAnimation(self._shadow, b"color")
        self._shadow_color.setDuration(210)
        self._shadow_color.setEasingCurve(QtCore.QEasingCurve.Type.OutCubic)
        self._hover_animation.addAnimation(self._shadow_blur)
        self._hover_animation.addAnimation(self._shadow_offset)
        self._hover_animation.addAnimation(self._shadow_color)

    def enterEvent(self, event):
        self._animate_hover(True)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._animate_hover(False)
        super().leaveEvent(event)

    def _animate_hover(self, hovered: bool):
        self._hover_animation.stop()
        self._shadow_blur.setStartValue(self._shadow.blurRadius())
        self._shadow_blur.setEndValue(24 if hovered else 0)
        self._shadow_offset.setStartValue(self._shadow.offset())
        self._shadow_offset.setEndValue(QtCore.QPointF(0, 3 if hovered else 0))
        end_color = QtGui.QColor(self._hover_color)
        end_color.setAlpha(65 if hovered else 0)
        self._shadow_color.setStartValue(self._shadow.color())
        self._shadow_color.setEndValue(end_color)
        self._hover_animation.start()

    def set_hover_color(self, color: str):
        self._hover_color = QtGui.QColor(color)


class AnimatedButton(QtWidgets.QPushButton):
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        self._shadow = QtWidgets.QGraphicsDropShadowEffect(self)
        self._shadow.setBlurRadius(0)
        self._shadow.setOffset(0, 0)
        self._hover_color = QtGui.QColor("#8cb8f8")
        self._shadow.setColor(QtGui.QColor(0, 0, 0, 0))
        self.setGraphicsEffect(self._shadow)
        self._hover_animation = QtCore.QParallelAnimationGroup(self)
        self._shadow_blur = QtCore.QPropertyAnimation(self._shadow, b"blurRadius")
        self._shadow_blur.setDuration(190)
        self._shadow_blur.setEasingCurve(QtCore.QEasingCurve.Type.OutCubic)
        self._shadow_offset = QtCore.QPropertyAnimation(self._shadow, b"offset")
        self._shadow_offset.setDuration(190)
        self._shadow_offset.setEasingCurve(QtCore.QEasingCurve.Type.OutCubic)
        self._shadow_color = QtCore.QPropertyAnimation(self._shadow, b"color")
        self._shadow_color.setDuration(210)
        self._shadow_color.setEasingCurve(QtCore.QEasingCurve.Type.OutCubic)
        self._hover_animation.addAnimation(self._shadow_blur)
        self._hover_animation.addAnimation(self._shadow_offset)
        self._hover_animation.addAnimation(self._shadow_color)

    def enterEvent(self, event):
        self._animate_hover(True)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._animate_hover(False)
        super().leaveEvent(event)

    def _animate_hover(self, hovered: bool):
        self._hover_animation.stop()
        self._shadow_blur.setStartValue(self._shadow.blurRadius())
        self._shadow_blur.setEndValue(24 if hovered else 0)
        self._shadow_offset.setStartValue(self._shadow.offset())
        self._shadow_offset.setEndValue(QtCore.QPointF(0, 3 if hovered else 0))
        end_color = QtGui.QColor(self._hover_color)
        end_color.setAlpha(65 if hovered else 0)
        self._shadow_color.setStartValue(self._shadow.color())
        self._shadow_color.setEndValue(end_color)
        self._hover_animation.start()

    def set_hover_color(self, color: str):
        self._hover_color = QtGui.QColor(color)


def music_note_pixmap(size: int, color: str) -> QtGui.QPixmap:
    pixmap = QtGui.QPixmap(size, size)
    pixmap.fill(QtCore.Qt.GlobalColor.transparent)
    painter = QtGui.QPainter(pixmap)
    painter.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
    scale = size / 64.0
    pen = QtGui.QPen(
        QtGui.QColor(color),
        max(2.0, size * 0.075),
        QtCore.Qt.PenStyle.SolidLine,
        QtCore.Qt.PenCapStyle.RoundCap,
        QtCore.Qt.PenJoinStyle.RoundJoin,
    )
    painter.setPen(pen)
    painter.drawLine(
        QtCore.QPointF(25 * scale, 18 * scale),
        QtCore.QPointF(25 * scale, 43 * scale),
    )
    painter.drawLine(
        QtCore.QPointF(25 * scale, 18 * scale),
        QtCore.QPointF(45 * scale, 11 * scale),
    )
    painter.drawLine(
        QtCore.QPointF(45 * scale, 11 * scale),
        QtCore.QPointF(45 * scale, 36 * scale),
    )
    painter.setBrush(QtGui.QColor(color))
    painter.drawEllipse(QtCore.QPointF(19 * scale, 45 * scale), 7 * scale, 5 * scale)
    painter.drawEllipse(QtCore.QPointF(39 * scale, 38 * scale), 7 * scale, 5 * scale)
    painter.end()
    return pixmap


def ui_icon(name: str, color: str, size: int = 20) -> QtGui.QIcon:
    pixmap = QtGui.QPixmap(size, size)
    pixmap.fill(QtCore.Qt.GlobalColor.transparent)
    painter = QtGui.QPainter(pixmap)
    painter.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
    scale = size / 24.0
    pen = QtGui.QPen(
        QtGui.QColor(color),
        max(1.6, size * 0.095),
        QtCore.Qt.PenStyle.SolidLine,
        QtCore.Qt.PenCapStyle.RoundCap,
        QtCore.Qt.PenJoinStyle.RoundJoin,
    )
    painter.setPen(pen)
    painter.setBrush(QtCore.Qt.BrushStyle.NoBrush)

    def point(x, y):
        return QtCore.QPointF(x * scale, y * scale)

    if name == "play":
        path = QtGui.QPainterPath()
        path.moveTo(point(8, 5))
        path.lineTo(point(19, 12))
        path.lineTo(point(8, 19))
        path.closeSubpath()
        painter.setPen(QtCore.Qt.PenStyle.NoPen)
        painter.setBrush(QtGui.QColor(color))
        painter.drawPath(path)
    elif name == "pause":
        painter.setPen(QtCore.Qt.PenStyle.NoPen)
        painter.setBrush(QtGui.QColor(color))
        painter.drawRoundedRect(QtCore.QRectF(6 * scale, 5 * scale, 4 * scale, 14 * scale), 1, 1)
        painter.drawRoundedRect(QtCore.QRectF(14 * scale, 5 * scale, 4 * scale, 14 * scale), 1, 1)
    elif name in {"previous", "next"}:
        direction = -1 if name == "previous" else 1
        path = QtGui.QPainterPath()
        if direction < 0:
            path.moveTo(point(17, 5))
            path.lineTo(point(8, 12))
            path.lineTo(point(17, 19))
            painter.drawLine(point(5, 5), point(5, 19))
        else:
            path.moveTo(point(7, 5))
            path.lineTo(point(16, 12))
            path.lineTo(point(7, 19))
            painter.drawLine(point(19, 5), point(19, 19))
        path.closeSubpath()
        painter.setPen(QtCore.Qt.PenStyle.NoPen)
        painter.setBrush(QtGui.QColor(color))
        painter.drawPath(path)
    elif name == "close":
        painter.drawLine(point(7, 7), point(17, 17))
        painter.drawLine(point(17, 7), point(7, 17))
    elif name == "home":
        path = QtGui.QPainterPath()
        path.moveTo(point(3, 11))
        path.lineTo(point(12, 4))
        path.lineTo(point(21, 11))
        path.moveTo(point(6, 10))
        path.lineTo(point(6, 20))
        path.lineTo(point(18, 20))
        path.lineTo(point(18, 10))
        painter.drawPath(path)
        painter.drawLine(point(10, 20), point(10, 14))
        painter.drawLine(point(14, 20), point(14, 14))
    elif name == "library":
        painter.drawRoundedRect(QtCore.QRectF(4 * scale, 4 * scale, 16 * scale, 16 * scale), 2, 2)
        painter.drawLine(point(8, 8), point(16, 8))
        painter.drawLine(point(8, 12), point(16, 12))
        painter.drawLine(point(8, 16), point(14, 16))
    elif name == "settings":
        for y, x in ((6, 9), (12, 15), (18, 11)):
            painter.drawLine(point(4, y), point(20, y))
            painter.setBrush(QtGui.QColor(color))
            painter.drawEllipse(point(x, y), 2.2 * scale, 2.2 * scale)
            painter.setBrush(QtCore.Qt.BrushStyle.NoBrush)

    painter.end()
    return QtGui.QIcon(pixmap)


class TrackCard(AnimatedButton):
    def __init__(
        self,
        track: Track,
        cover: QtGui.QPixmap | None,
        accent: str,
        parent=None,
    ):
        super().__init__("", parent)
        self.track_id = track.id
        self.set_hover_color(accent)
        self.setObjectName("trackCard")
        self.setFixedSize(190, 250)
        self.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)

        art = QtWidgets.QLabel()
        art.setObjectName("trackCardArt")
        art.setFixedSize(168, 146)
        art.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        if cover:
            art.setPixmap(cover.scaled(
                168,
                146,
                QtCore.Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                QtCore.Qt.TransformationMode.SmoothTransformation,
            ))
        else:
            art.setPixmap(music_note_pixmap(58, accent))
        layout.addWidget(art)

        title = QtWidgets.QLabel(track.title)
        title.setObjectName("trackCardTitle")
        title.setMaximumWidth(168)
        title.setWordWrap(True)
        title.setAlignment(QtCore.Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(title)

        artist = QtWidgets.QLabel(track.artist or "")
        artist.setObjectName("trackCardArtist")
        artist.setMaximumWidth(168)
        artist.setWordWrap(True)
        artist.setAlignment(QtCore.Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(artist)
