import os

from PyQt6 import QtCore, QtGui, QtWidgets

from .config import APP_NAME, BASE_DIR, TEXTS, AppSettings
from .library import Library
from .player import Player
from .library_actions import LibraryActionsMixin
from .playback_actions import PlaybackActionsMixin
from .settings_ui import SettingsUIMixin
from .window_ui import WindowUIMixin


class MainWindow(
    WindowUIMixin,
    SettingsUIMixin,
    LibraryActionsMixin,
    PlaybackActionsMixin,
    QtWidgets.QMainWindow,
):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self._responsive_layout_timer = QtCore.QTimer(self)
        self._responsive_layout_timer.setSingleShot(True)
        self._responsive_layout_timer.setInterval(80)
        self._responsive_layout_timer.timeout.connect(
            self._update_responsive_player_layout
        )
        self.resize(1180, 760)
        self.setMinimumSize(1080, 820)

        self.preferences = AppSettings()
        self._text_widgets = []
        self._placeholder_widgets = []
        self._settings_ui = None
        self._cover_cache: dict[str, QtGui.QPixmap] = {}
        self._album_art_has_cover = False
        self.library = Library()
        self._normalization_failures = self.library.normalize_missing_gains()
        self.tracks_by_id = {t.id: t for t in self.library.tracks}

        self.player = Player()
        self.player.ended.connect(self._on_ended)
        self.player.trackChanged.connect(self._on_track_changed)
        self.player.positionChanged.connect(self._on_position)
        self.player.durationChanged.connect(self._on_duration)
        self.player.errorOccured.connect(self._on_error)
        self.player.stateChanged.connect(self._on_state_changed)

        self.playlist_ids: list[str] = (
            [self.library.tracks[0].id] if self.library.tracks else []
        )

        self._build_ui()
        if self.playlist_ids:
            self.library_page.selected_id = self.playlist_ids[0]
        self._update_responsive_player_layout()
        self._apply_theme()
        self._apply_language()
        self._refresh_library_list()
        self._sync_player_from_playlist()
        self._refresh_playlist_list()
        self._apply_brand_icon()
        if self.preferences.load_error:
            QtCore.QTimer.singleShot(0, self._show_settings_load_warning)
        if self._normalization_failures:
            QtCore.QTimer.singleShot(
                0,
                lambda: self._show_normalization_warning(self._normalization_failures),
            )

        self._animTimer = QtCore.QTimer(self)
        self._animTimer.setInterval(30)
        self._animTimer.timeout.connect(self._tick_playing_animation)
        self._playing = False
        self._animTimer.start()

    def _text(self, key: str) -> str:
        return TEXTS[self.preferences.language][key]

    def _register_text(self, widget, key: str):
        self._set_widget_text(widget, key)
        self._text_widgets.append((widget, key))
        return widget

    def _set_widget_text(self, widget, key: str):
        if isinstance(widget, QtWidgets.QGroupBox):
            widget.setTitle(self._text(key))
        else:
            widget.setText(self._text(key))

    def _update_responsive_player_layout(self):
        compact = self.height() < 740
        if self.height() < 700:
            art_size = 92
        else:
            art_size = 108 if compact else 132
        art_size = QtCore.QSize(art_size, art_size)
        if self.lblAlbumArt.size() != art_size:
            self.lblAlbumArt.setFixedSize(art_size)
            self.cover_frame.setFixedSize(art_size + QtCore.QSize(16, 16))
        visualizer_height = 52 if compact else 66
        if self.visualizer.minimumHeight() != visualizer_height:
            self.visualizer.setMinimumHeight(visualizer_height)
        spacing = 4 if compact else 9
        if self._now_layout.spacing() != spacing:
            self._now_layout.setSpacing(spacing)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, "_now_layout"):
            self._responsive_layout_timer.start()

    def _format_track_count(self, count: int) -> str:
        if self.preferences.language == "en":
            noun = self._text("track") if count == 1 else self._text("tracks")
        else:
            last_two = count % 100
            last_digit = count % 10
            if 11 <= last_two <= 14:
                noun = self._text("track_many")
            elif last_digit == 1:
                noun = self._text("track_one")
            elif 2 <= last_digit <= 4:
                noun = self._text("track_few")
            else:
                noun = self._text("track_many")
        return f"{count} {noun}"

    def _open_library(self):
        self.library_page.refresh()
        self._navigate_to("library")

    def _open_settings(self):
        self._navigate_to("settings")

    def _navigate_to(self, page_name: str):
        page = self._pages_by_name.get(page_name)
        if page is None:
            return
        if self._page_animation:
            self._page_animation.stop()
            if self._page_animation_widget is not None and self._page_animation_end is not None:
                self._page_animation_widget.setGeometry(self._page_animation_end)
        if self.pages.currentWidget() is page:
            return
        self.pages.setCurrentWidget(page)
        nav_button = {
            "home": self.home_button,
            "library": self.library_button,
            "settings": self.settings_button,
        }.get(page_name)
        if nav_button:
            nav_button.setChecked(True)
        self._update_button_icons()
        end = page.geometry()
        start = QtCore.QRect(end)
        start.translate(14, 0)
        page.setGeometry(start)
        animation = QtCore.QPropertyAnimation(page, b"geometry", self)
        animation.setDuration(210)
        animation.setStartValue(start)
        animation.setEndValue(end)
        animation.setEasingCurve(QtCore.QEasingCurve.Type.OutCubic)
        self._page_animation = animation
        self._page_animation_widget = page
        self._page_animation_end = end
        animation.start()

    def _apply_brand_icon(self):
        # Optional icons if exists
        for fname in ("foto.ico", "logos.ico", "root.png"):
            p = os.path.join(BASE_DIR, fname)
            if os.path.exists(p):
                try:
                    if fname.endswith('.ico'):
                        self.setWindowIcon(QtGui.QIcon(p))
                    else:
                        self.setWindowIcon(QtGui.QIcon(QtGui.QPixmap(p)))
                except Exception:
                    pass
                break
