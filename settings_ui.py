from PyQt6 import QtCore, QtGui, QtWidgets, QtMultimedia

from .config import LANGUAGES, THEME_IDS, THEMES
from .widgets import (
    AnimatedButton,
    HoverButton,
    fordio_logo_pixmap,
    music_note_pixmap,
    ui_icon,
)


class SettingsUIMixin:
    def _apply_language(self):
        for widget, key in self._text_widgets:
            self._set_widget_text(widget, key)
        for widget, key in self._placeholder_widgets:
            widget.setPlaceholderText(self._text(key))

        self.library_page.add_button.setText(self._text("add_music"))
        self.library_page.favorite_button.setText(self._text("favorites"))
        self.library_page.playlist_button.setText(self._text("add_to_playlist"))
        self.library_page.remove_button.setText(self._text("remove_selected"))
        self.library_page.search.setPlaceholderText(self._text("search"))
        self.library_page.refresh()
        index = self.player.current_index
        track_id = self.player.playlist[index] if 0 <= index < len(self.player.playlist) else None
        track = self.tracks_by_id.get(track_id) if track_id else None
        if track is None:
            self.lblNowTitle.setText("—")
            self.lblNowArtist.setText(self._text("select_track"))
        else:
            self.lblNowTitle.setText(track.title)
            self.lblNowArtist.setText(track.artist or self._text("unknown_artist"))
        self._refresh_library_list()
        self._update_settings_language()

    def _apply_theme(self):
        colors = self._theme_colors()
        accent = QtGui.QColor(colors["accent"])
        accent_rgb = f"{accent.red()}, {accent.green()}, {accent.blue()}"
        home_glow = (
            "qradialgradient("
            "cx: 0.72, cy: 0.04, radius: 0.88, "
            "fx: 0.72, fy: 0.04, "
            f"stop: 0 rgba({accent_rgb}, 42), "
            f"stop: 0.55 rgba({accent_rgb}, 16), "
            f"stop: 1 rgba({accent_rgb}, 0))"
        )
        root_glow = (
            "qradialgradient("
            "cx: 0.22, cy: 0.98, radius: 0.62, "
            "fx: 0.22, fy: 0.98, "
            f"stop: 0 rgba({accent_rgb}, 26), "
            f"stop: 0.55 rgba({accent_rgb}, 9), "
            f"stop: 1 rgba({accent_rgb}, 0))"
        )
        stylesheet = """
            QWidget {
                color: @text;
                font-family: "Segoe UI", "Arial";
                font-size: 10.5pt;
            }
            QMainWindow, QDialog { background-color: @window; }
            QWidget#root { background: @root_glow; }
            QFrame#sidebar {
                background-color: @panel;
                border: 1px solid @border;
                border-radius: 16px;
            }
            QFrame#sidebarDivider {
                background-color: @border;
                border: none;
            }
            QWidget#homePage { background: @home_glow; }
            QWidget#libraryPage, QWidget#settingsPage { background: transparent; }
            QLabel#pageTitle {
                color: @text;
                font-size: 20pt;
                font-weight: 700;
            }
            QPushButton#navButton {
                text-align: left;
                min-height: 44px;
                padding: 9px 13px;
                border: 1px solid transparent;
                border-radius: 10px;
                background: transparent;
                color: @subtle;
                font-weight: 600;
            }
            QPushButton#navButton::icon { width: 18px; height: 18px; }
            QPushButton#navButton:hover {
                background-color: @selected;
                color: @text;
            }
            QPushButton#navButton:checked {
                background-color: @selected;
                border-color: @border;
                border-left: 3px solid @accent;
                color: @accent;
            }
            QLabel#libraryTitle {
                font-size: 20pt;
                font-weight: 700;
            }
            QLabel#libraryEmpty {
                min-height: 220px;
                color: @muted;
                font-size: 12pt;
            }
            QScrollArea {
                background: transparent;
                border: none;
            }
            QScrollArea > QWidget > QWidget { background: transparent; }
            QPushButton#trackCard {
                text-align: left;
                background-color: @panel;
                border: 1px solid @border;
                border-radius: 14px;
                padding: 0px;
            }
            QPushButton#trackCard:hover {
                background-color: @selected;
                border-color: @accent;
            }
            QPushButton#trackCard:checked {
                background-color: @selected;
                border: 2px solid @accent;
            }
            QLabel#trackCardArt {
                background-color: @field;
                border: 1px solid @border;
                border-radius: 10px;
                color: @accent;
                font-size: 34pt;
            }
            QLabel#trackCardTitle { font-weight: 700; }
            QLabel#trackCardArtist { color: @muted; font-size: 9pt; }
            QGroupBox {
                background-color: @panel;
                border: 1px solid @border;
                border-radius: 16px;
                margin-top: 20px;
                padding: 12px 14px 12px;
            }
            QGroupBox::title {
                color: @subtle;
                subcontrol-origin: margin;
                left: 16px;
                padding: 0 6px;
            }
            QListWidget {
                background-color: @field;
                border: 1px solid @border;
                border-radius: 10px;
                outline: none;
                padding: 5px;
            }
            QListWidget::item {
                min-height: 34px;
                padding: 5px 9px;
                border-radius: 7px;
            }
            QListWidget::item:hover { background-color: @panel; }
            QListWidget::item:selected {
                background-color: @selected;
                color: @selected_text;
            }
            QListWidget::item:disabled {
                color: @muted;
                padding: 18px;
            }
            QListWidget {
                icon-size: 42px;
            }
            QPushButton, QToolButton {
                background-color: @panel;
                border: 1px solid @border;
                border-radius: 9px;
                padding: 7px 11px;
                color: @text;
                font-weight: 600;
            }
            QPushButton:hover, QToolButton:hover { background-color: @selected; }
            QPushButton:pressed, QToolButton:pressed { background-color: @border; }
            QPushButton#primaryButton, QToolButton#playButton {
                background-color: @accent;
                border-color: @accent;
                color: @accent_text;
                font-weight: 700;
            }
            QPushButton#primaryButton:hover, QToolButton#playButton:hover {
                background-color: @accent_hover;
            }
            QToolButton {
                min-width: 40px;
                min-height: 38px;
                padding: 4px;
                font-size: 13pt;
                font-weight: 600;
            }
            QToolButton#playButton {
                min-width: 54px;
                min-height: 48px;
                padding: 0px;
                border-radius: 14px;
                font-size: 16pt;
            }
            QLineEdit {
                background-color: @field;
                border: 1px solid @border;
                border-radius: 10px;
                padding: 11px 13px;
                selection-background-color: @selected;
            }
            QLineEdit:focus { border-color: @accent; }
            QSlider { background: transparent; }
            QSlider::groove:horizontal {
                height: 5px;
                background: @border;
                border-radius: 2px;
            }
            QSlider::sub-page:horizontal { background: @accent; border-radius: 2px; }
            QSlider::handle:horizontal {
                width: 13px;
                height: 13px;
                margin: -5px 0;
                background: @accent_hover;
                border: 2px solid @accent;
                border-radius: 7px;
            }
            QCheckBox { spacing: 8px; color: @subtle; }
            QCheckBox::indicator {
                width: 16px;
                height: 16px;
                border: 1px solid @border;
                border-radius: 5px;
                background: @field;
            }
            QCheckBox::indicator:checked {
                background: @accent;
                border-color: @accent;
            }
            QLabel#appTitle {
                color: @accent;
                font-size: 18pt;
                font-weight: 700;
                letter-spacing: 1.5px;
            }
            QLabel#libraryCount, QLabel#mutedLabel, QLabel#settingsDescription {
                color: @muted;
            }
            QLabel#trackTitle {
                color: @text;
                font-size: 22pt;
                font-weight: 700;
            }
            QLabel#trackArtist { color: @subtle; font-size: 11pt; }
            QLabel#coverCaption {
                color: @muted;
                font-size: 8pt;
                font-weight: 700;
                letter-spacing: 1px;
            }
            QLabel#coverFooter {
                color: @muted;
                font-size: 7pt;
                letter-spacing: 1px;
            }
            QFrame#albumArtFrame {
                background-color: @field;
                border: 1px solid @border;
                border-radius: 15px;
            }
            QLabel#albumArt {
                background-color: @selected;
                border: none;
                border-radius: 9px;
                color: @accent;
                font-size: 42pt;
            }
            QFrame#miniPlayer {
                background-color: @panel;
                border: 1px solid @border;
                border-radius: 18px;
            }
            QLabel#miniArt {
                background-color: @selected;
                border: 1px solid @border;
                border-radius: 10px;
                color: @accent;
                font-size: 18pt;
            }
            QLabel#miniTitle {
                font-size: 11pt;
                font-weight: 700;
            }
            QLabel#miniArtist {
                color: @subtle;
                font-size: 9pt;
            }
            QToolButton#miniControl {
                min-width: 34px;
                min-height: 34px;
                padding: 0px;
                border-radius: 17px;
                font-size: 11pt;
            }
            QToolButton#miniPlay {
                min-width: 42px;
                min-height: 42px;
                padding: 0px;
                border-radius: 21px;
                background-color: @accent;
                border-color: @accent;
                color: @accent_text;
                font-size: 13pt;
                font-weight: 700;
            }
            QToolButton#miniPlay:hover {
                background-color: @accent_hover;
            }
            QLabel#settingsTitle { font-size: 15pt; font-weight: 600; }
            QPushButton#languageOption:checked {
                background-color: @selected;
                border-color: @accent;
                color: @selected_text;
            }
            QPushButton#themeCard {
                padding: 6px;
                border-radius: 8px;
            }
            QPushButton#themeCard:checked {
                background-color: @selected;
                border: 2px solid @accent;
            }
            QScrollBar:vertical {
                width: 8px;
                margin: 3px 1px;
                background: transparent;
            }
            QScrollBar::handle:vertical {
                min-height: 24px;
                background: @border;
                border-radius: 4px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
        """
        for key in sorted(colors, key=len, reverse=True):
            value = colors[key]
            stylesheet = stylesheet.replace(f"@{key}", value)
        stylesheet = stylesheet.replace("@home_glow", home_glow)
        stylesheet = stylesheet.replace("@root_glow", root_glow)
        self.setStyleSheet(stylesheet)
        self.seasonal_decorations.set_theme(
            self.preferences.theme,
            colors["accent"],
        )
        self.brand_icon.setPixmap(
            fordio_logo_pixmap(38, colors["accent"], colors["accent_text"])
        )
        self.visualizer.set_colors(colors["accent"], colors["border"])
        self.library_page.mini_visualizer.set_colors(colors["accent"], colors["border"])
        if not self._album_art_has_cover:
            self.lblAlbumArt.setPixmap(music_note_pixmap(66, colors["accent"]))
        if not self.library_page._mini_art_has_cover:
            self.library_page.mini_art.setPixmap(music_note_pixmap(30, colors["accent"]))
        self._update_button_icons(colors)

    def _build_settings_page(self):
        dialog = self.settings_page
        dialog_layout = dialog.layout()

        title = QtWidgets.QLabel()
        title.setObjectName("settingsTitle")
        description = QtWidgets.QLabel()
        description.setObjectName("settingsDescription")
        description.setWordWrap(True)
        language_title = QtWidgets.QLabel()
        language_title.setObjectName("settingsTitle")
        language_help = QtWidgets.QLabel()
        language_help.setObjectName("settingsDescription")
        language_help.setWordWrap(True)
        appearance_title = QtWidgets.QLabel()
        appearance_title.setObjectName("settingsTitle")
        theme_help = QtWidgets.QLabel()
        theme_help.setObjectName("settingsDescription")
        theme_help.setWordWrap(True)

        dialog_layout.addWidget(title)
        dialog_layout.addWidget(description)
        dialog_layout.addSpacing(6)
        dialog_layout.addWidget(language_title)
        dialog_layout.addWidget(language_help)

        language_row = QtWidgets.QHBoxLayout()
        language_row.setSpacing(10)
        language_group = QtWidgets.QButtonGroup(dialog)
        language_group.setExclusive(True)
        language_buttons = {}
        for language in LANGUAGES:
            button = AnimatedButton()
            button.setObjectName("languageOption")
            button.setCheckable(True)
            button.setMinimumWidth(130)
            button.setChecked(self.preferences.language == language)
            language_group.addButton(button)
            language_row.addWidget(button)
            language_buttons[language] = button
            button.clicked.connect(
                lambda checked, value=language: (
                    self._set_preference("language", value) if checked else None
                )
            )
        language_row.addStretch(1)
        dialog_layout.addLayout(language_row)
        dialog_layout.addSpacing(8)

        dialog_layout.addWidget(appearance_title)
        dialog_layout.addWidget(theme_help)
        theme_grid = QtWidgets.QGridLayout()
        theme_grid.setHorizontalSpacing(10)
        theme_grid.setVerticalSpacing(10)
        theme_cards = {}
        for index, theme_id in enumerate(THEME_IDS):
            button, label = self._create_theme_card(theme_id)
            button.setChecked(self.preferences.theme == theme_id)
            row, column = divmod(index, 3)
            if index == len(THEME_IDS) - 1:
                column = 1
            theme_grid.addWidget(button, row, column)
            theme_cards[theme_id] = (button, label)
            button.clicked.connect(
                lambda checked, value=theme_id: (
                    self._set_preference("theme", value) if checked else None
                )
            )
        dialog_layout.addLayout(theme_grid)

        footer = QtWidgets.QHBoxLayout()
        footer.addStretch(1)
        close_button = AnimatedButton()
        close_button.clicked.connect(lambda: self._navigate_to("home"))
        footer.addWidget(close_button)
        dialog_layout.addLayout(footer)

        self._settings_ui = {
            "dialog": dialog,
            "title": title,
            "description": description,
            "language_title": language_title,
            "language_help": language_help,
            "appearance_title": appearance_title,
            "theme_help": theme_help,
            "language_buttons": language_buttons,
            "theme_cards": theme_cards,
            "close_button": close_button,
        }
        self._update_settings_language()

    def _colors_for_theme(self, theme_id: str):
        if theme_id != "system":
            return THEMES[theme_id]
        palette = QtWidgets.QApplication.palette()
        window = palette.color(QtGui.QPalette.ColorRole.Window)
        field = palette.color(QtGui.QPalette.ColorRole.Base)
        text = palette.color(QtGui.QPalette.ColorRole.WindowText)
        accent = palette.color(QtGui.QPalette.ColorRole.Highlight)
        dark = window.lightness() < 128
        muted = text.lighter(140) if dark else text.darker(140)
        border = field.lighter(135) if dark else field.darker(115)
        hover = accent.lighter(115) if dark else accent.darker(110)
        selected_text = palette.color(QtGui.QPalette.ColorRole.HighlightedText)

        return {
            "window": window.name(),
            "panel": palette.color(QtGui.QPalette.ColorRole.Button).name(),
            "field": field.name(),
            "border": border.name(),
            "text": text.name(),
            "subtle": text.name(),
            "muted": muted.name(),
            "accent": accent.name(),
            "accent_hover": hover.name(),
            "accent_text": selected_text.name(),
            "selected": accent.name(),
            "selected_text": selected_text.name(),
        }

    def _create_theme_card(self, theme_id: str):
        colors = self._colors_for_theme(theme_id)
        button = AnimatedButton()
        button.setObjectName("themeCard")
        button.setCheckable(True)
        button.setFixedSize(136, 104)
        button.setAccessibleName(self._text(f"theme_{theme_id}"))

        card_layout = QtWidgets.QVBoxLayout(button)
        card_layout.setContentsMargins(7, 7, 7, 5)
        card_layout.setSpacing(5)

        preview = QtWidgets.QFrame()
        preview.setAttribute(QtCore.Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        preview.setFixedHeight(54)
        preview.setStyleSheet(
            f"background-color: {colors['window']}; border: 1px solid {colors['border']};"
            "border-radius: 4px;"
        )
        preview_layout = QtWidgets.QHBoxLayout(preview)
        preview_layout.setContentsMargins(5, 5, 5, 5)
        preview_layout.setSpacing(5)

        sidebar = QtWidgets.QFrame()
        sidebar.setFixedWidth(12)
        sidebar.setStyleSheet(f"background-color: {colors['panel']}; border: none;")
        preview_layout.addWidget(sidebar)

        sample = QtWidgets.QVBoxLayout()
        sample.setContentsMargins(0, 0, 0, 0)
        sample.setSpacing(4)
        accent_line = QtWidgets.QFrame()
        accent_line.setFixedHeight(8)
        accent_line.setStyleSheet(f"background-color: {colors['accent']}; border: none;")
        secondary_line = QtWidgets.QFrame()
        secondary_line.setFixedHeight(5)
        secondary_line.setStyleSheet(f"background-color: {colors['muted']}; border: none;")
        sample.addWidget(accent_line)
        sample.addWidget(secondary_line)
        sample.addStretch(1)
        preview_layout.addLayout(sample, 1)
        card_layout.addWidget(preview)

        label = QtWidgets.QLabel()
        label.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        label.setAttribute(QtCore.Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        card_layout.addWidget(label)
        return button, label

    def _set_preference(self, key: str, value: str):
        old_value = getattr(self.preferences, key)
        if old_value == value:
            return
        setattr(self.preferences, key, value)
        try:
            self.preferences.save()
        except OSError as error:
            setattr(self.preferences, key, old_value)
            self._apply_theme()
            self._apply_language()
            message = self._text("settings_save_error").format(error=error)
            QtWidgets.QMessageBox.warning(self, self._text("settings_title"), message)
            return

        if key == "theme":
            self._apply_theme()
        else:
            self._apply_language()
        self._update_settings_language()

    def _show_normalization_warning(self, track_names: list[str]):
        tracks = "\n".join(f"- {name}" for name in track_names)
        message = self._text("normalization_warning").format(tracks=tracks)
        QtWidgets.QMessageBox.warning(
            self,
            self._text("normalization_warning_title"),
            message,
        )

    def _show_settings_load_warning(self):
        message = self._text("settings_load_error").format(error=self.preferences.load_error)
        QtWidgets.QMessageBox.warning(self, self._text("settings_title"), message)

    def _theme_colors(self):
        return self._colors_for_theme(self.preferences.theme)

    def _update_button_icons(self, colors=None):
        colors = colors or self._theme_colors()
        for button in self.findChildren(AnimatedButton) + self.findChildren(HoverButton):
            button.set_hover_color(colors["accent"])
        nav_items = (
            (self.home_button, "home"),
            (self.library_button, "library"),
            (self.settings_button, "settings"),
        )
        for button, name in nav_items:
            icon_color = colors["accent"] if button.isChecked() else colors["muted"]
            button.setIcon(ui_icon(name, icon_color))
        for button, name in (
            (self.tbPrevious, "previous"),
            (self.tbNext, "next"),
            (self.library_page.mini_previous, "previous"),
            (self.library_page.mini_next, "next"),
        ):
            button.setIcon(ui_icon(name, colors["subtle"]))
        is_playing = self.player.state() == QtMultimedia.QMediaPlayer.PlaybackState.PlayingState
        play_color = colors["accent_text"]
        play_name = "pause" if is_playing else "play"
        self.tbPlay.setIcon(ui_icon(play_name, play_color, 24))
        self.library_page.mini_play.setIcon(ui_icon(play_name, play_color))
        self.library_page.mini_close.setIcon(ui_icon("close", colors["muted"], 18))

    def _update_settings_language(self):
        if not self._settings_ui:
            return
        ui = self._settings_ui
        labels = (
            ("title", "settings_title"),
            ("description", "settings_intro"),
            ("language_title", "language"),
            ("language_help", "language_help"),
            ("appearance_title", "appearance"),
            ("theme_help", "theme_help"),
        )
        for widget_key, text_key in labels:
            ui[widget_key].setText(self._text(text_key))
        ui["close_button"].setText(self._text("done"))
        for language, button in ui["language_buttons"].items():
            text_key = "english" if language == "en" else "russian"
            button.setText(self._text(text_key))
            button.setChecked(self.preferences.language == language)
        for theme_id, (button, label) in ui["theme_cards"].items():
            label.setText(self._text(f"theme_{theme_id}"))
            button.setAccessibleName(label.text())
            button.setChecked(self.preferences.theme == theme_id)
