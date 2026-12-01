import math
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


class SeasonalDecorations(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._theme = ""
        self._accent = QtGui.QColor("#ffffff")
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_NoSystemBackground)
        self.setFocusPolicy(QtCore.Qt.FocusPolicy.NoFocus)
        if parent is not None:
            self.setGeometry(parent.rect())
            parent.installEventFilter(self)

    def set_theme(self, theme: str, accent: str):
        self._theme = theme
        self._accent = QtGui.QColor(accent)
        self.setVisible(theme == "christmas")
        self.update()

    def eventFilter(self, watched, event):
        if (
            watched is self.parentWidget()
            and event.type() == QtCore.QEvent.Type.Resize
        ):
            self.setGeometry(watched.rect())
        return super().eventFilter(watched, event)

    def paintEvent(self, event):
        if self._theme != "christmas":
            return

        painter = QtGui.QPainter(self)
        painter.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        self._draw_christmas(painter)
        painter.end()

    def _draw_christmas(self, painter):
        width = self.width()
        snow = QtGui.QColor("#dcebe1")
        snow.setAlpha(125)
        self._draw_snowflake(
            painter,
            QtCore.QPointF(width - 68, 64),
            36,
            snow,
        )
        snow.setAlpha(85)
        self._draw_snowflake(
            painter,
            QtCore.QPointF(width - 120, 108),
            19,
            snow,
        )
        snow.setAlpha(72)
        self._draw_snowflake(
            painter,
            QtCore.QPointF(width - 24, 142),
            15,
            snow,
        )
        self._draw_tree(
            painter,
            QtCore.QPointF(width - 190, 72),
            46,
        )

    def _draw_snowflake(self, painter, center, size, color):
        painter.setPen(
            QtGui.QPen(
                color,
                1.6,
                QtCore.Qt.PenStyle.SolidLine,
                QtCore.Qt.PenCapStyle.RoundCap,
            )
        )
        radius = size * 0.5
        for angle in range(0, 360, 60):
            radians = math.radians(angle)
            dx = math.cos(radians)
            dy = math.sin(radians)
            end = QtCore.QPointF(
                center.x() + dx * radius,
                center.y() + dy * radius,
            )
            painter.drawLine(center, end)
            branch_start = QtCore.QPointF(
                center.x() + dx * radius * 0.62,
                center.y() + dy * radius * 0.62,
            )
            for side in (-1, 1):
                branch_end = QtCore.QPointF(
                    branch_start.x() - dx * radius * 0.16 - dy * radius * 0.18 * side,
                    branch_start.y() - dy * radius * 0.16 + dx * radius * 0.18 * side,
                )
                painter.drawLine(branch_start, branch_end)

    def _draw_tree(self, painter, center, size):
        x, y = center.x(), center.y()
        green = QtGui.QColor("#83b88e")
        green.setAlpha(76)
        painter.setPen(QtCore.Qt.PenStyle.NoPen)
        painter.setBrush(green)
        for level in range(3):
            top = y - size * 0.45 + level * size * 0.22
            half_width = size * (0.18 + level * 0.13)
            base = top + size * 0.36
            tree_level = QtGui.QPainterPath()
            tree_level.moveTo(x, top)
            tree_level.lineTo(x - half_width, base)
            tree_level.lineTo(x + half_width, base)
            tree_level.closeSubpath()
            painter.drawPath(tree_level)

        trunk = QtGui.QColor("#c79b6a")
        trunk.setAlpha(88)
        painter.setBrush(trunk)
        painter.drawRoundedRect(
            QtCore.QRectF(x - size * 0.045, y + size * 0.27, size * 0.09, size * 0.18),
            2,
            2,
        )

        ornament = QtGui.QColor(self._accent)
        ornament.setAlpha(150)
        painter.setBrush(ornament)
        for ox, oy in ((-0.15, -0.02), (0.14, 0.10), (-0.04, 0.22)):
            painter.drawEllipse(
                QtCore.QPointF(x + size * ox, y + size * oy),
                size * 0.035,
                size * 0.035,
            )

        star = QtGui.QPainterPath()
        for point in range(10):
            angle = -math.radians(90 + point * 36)
            radius = size * (0.09 if point % 2 == 0 else 0.04)
            position = QtCore.QPointF(
                x + math.cos(angle) * radius,
                y - size * 0.47 + math.sin(angle) * radius,
            )
            if point == 0:
                star.moveTo(position)
            else:
                star.lineTo(position)
        star.closeSubpath()
        painter.setBrush(QtGui.QColor("#e3bd68"))
        painter.drawPath(star)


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


def fordio_logo_pixmap(size: int, color: str, contrast: str) -> QtGui.QPixmap:
    pixmap = QtGui.QPixmap(size, size)
    pixmap.fill(QtCore.Qt.GlobalColor.transparent)
    painter = QtGui.QPainter(pixmap)
    painter.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)

    accent = QtGui.QColor(color)
    gradient = QtGui.QLinearGradient(0, 0, size, size)
    gradient.setColorAt(0, accent.lighter(118))
    gradient.setColorAt(1, accent.darker(112))
    painter.setBrush(gradient)
    painter.setPen(QtGui.QPen(accent.lighter(135), max(1.0, size * 0.035)))
    painter.drawRoundedRect(
        QtCore.QRectF(1, 1, size - 2, size - 2),
        size * 0.27,
        size * 0.27,
    )

    scale = size / 48.0
    painter.scale(scale, scale)
    note_color = QtGui.QColor(contrast)
    painter.setPen(
        QtGui.QPen(
            note_color,
            3.2,
            QtCore.Qt.PenStyle.SolidLine,
            QtCore.Qt.PenCapStyle.RoundCap,
            QtCore.Qt.PenJoinStyle.RoundJoin,
        )
    )
    painter.setBrush(QtCore.Qt.BrushStyle.NoBrush)
    notes = QtGui.QPainterPath()
    notes.moveTo(20, 15)
    notes.lineTo(20, 35)
    notes.moveTo(32, 11)
    notes.lineTo(32, 30)
    notes.moveTo(20, 15)
    notes.lineTo(32, 11)
    painter.drawPath(notes)

    painter.setPen(QtCore.Qt.PenStyle.NoPen)
    painter.setBrush(note_color)
    for x, y in ((16, 36), (28, 31)):
        painter.save()
        painter.translate(x, y)
        painter.rotate(-18)
        painter.drawEllipse(QtCore.QRectF(-5, -3, 10, 6))
        painter.restore()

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
