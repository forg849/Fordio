from PyQt6 import QtCore, QtWidgets

from .library import Track
from .widgets import AnimatedButton, HoverButton, TrackCard, VisualizerBars, music_note_pixmap, ui_icon


class LibraryPage(QtWidgets.QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main = main_window
        self.setObjectName("libraryPage")

        root = QtWidgets.QVBoxLayout(self)
        root.setContentsMargins(20, 18, 20, 18)
        root.setSpacing(12)

        header = QtWidgets.QHBoxLayout()
        title = QtWidgets.QLabel(main_window._text("library"))
        title.setObjectName("libraryTitle")
        header.addWidget(title)
        header.addStretch(1)
        self.add_button = AnimatedButton(main_window._text("add_music"))
        self.add_button.setObjectName("primaryButton")
        self.add_button.clicked.connect(main_window._add_music)
        header.addWidget(self.add_button)
        root.addLayout(header)

        controls = QtWidgets.QHBoxLayout()
        self.search = QtWidgets.QLineEdit()
        self.search.setPlaceholderText(main_window._text("search"))
        self.search.textChanged.connect(self.refresh)
        controls.addWidget(self.search, 1)
        self.favorite_button = AnimatedButton(main_window._text("favorites"))
        self.favorite_button.clicked.connect(main_window._toggle_favorite_selected)
        controls.addWidget(self.favorite_button)
        self.playlist_button = AnimatedButton(main_window._text("add_to_playlist"))
        self.playlist_button.clicked.connect(main_window._add_selected_to_playlist)
        controls.addWidget(self.playlist_button)
        self.remove_button = AnimatedButton(main_window._text("remove_selected"))
        self.remove_button.clicked.connect(main_window._remove_selected)
        controls.addWidget(self.remove_button)
        root.addLayout(controls)

        self.count_label = QtWidgets.QLabel()
        self.count_label.setObjectName("libraryCount")
        root.addWidget(self.count_label)

        self.scroll = QtWidgets.QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
        self.scroll.setAutoFillBackground(False)
        self.scroll.viewport().setAutoFillBackground(False)
        self.scroll.viewport().setStyleSheet("background: transparent;")
        self.scroll_content = QtWidgets.QWidget()
        self.scroll_content.setObjectName("libraryScrollContent")
        self.scroll_content.setAutoFillBackground(False)
        self.grid = QtWidgets.QGridLayout(self.scroll_content)
        self.grid.setContentsMargins(4, 4, 4, 4)
        self.grid.setSpacing(14)
        self.grid.setAlignment(QtCore.Qt.AlignmentFlag.AlignLeft | QtCore.Qt.AlignmentFlag.AlignTop)
        self.scroll.setWidget(self.scroll_content)
        root.addWidget(self.scroll, 1)

        self.selected_id: str | None = None
        self._grid_columns = 0

        self.mini_player = QtWidgets.QFrame(self)
        self.mini_player.setObjectName("miniPlayer")
        self.mini_player.setFixedHeight(74)
        self.mini_player.hide()

        mini_layout = QtWidgets.QHBoxLayout(self.mini_player)
        mini_layout.setContentsMargins(10, 9, 12, 9)
        mini_layout.setSpacing(10)
        self.mini_art = QtWidgets.QLabel()
        self.mini_art.setObjectName("miniArt")
        self.mini_art.setFixedSize(54, 54)
        self.mini_art.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.mini_art.setPixmap(music_note_pixmap(30, main_window._theme_colors()["accent"]))
        self._mini_art_has_cover = False
        mini_layout.addWidget(self.mini_art)

        mini_text = QtWidgets.QVBoxLayout()
        self.mini_title = QtWidgets.QLabel("—")
        self.mini_title.setObjectName("miniTitle")
        mini_text.addWidget(self.mini_title)
        self.mini_artist = QtWidgets.QLabel("")
        self.mini_artist.setObjectName("miniArtist")
        mini_text.addWidget(self.mini_artist)
        mini_layout.addLayout(mini_text, 1)

        self.mini_visualizer = VisualizerBars(bars=12, segments=4, parent=self.mini_player)
        self.mini_visualizer.setMinimumHeight(18)
        self.mini_visualizer.setMaximumHeight(24)
        mini_layout.addWidget(self.mini_visualizer, 1)

        self.mini_previous = HoverButton(self.mini_player)
        self.mini_previous.setObjectName("miniControl")
        self.mini_previous.setIcon(ui_icon("previous", main_window._theme_colors()["subtle"]))
        self.mini_previous.setIconSize(QtCore.QSize(18, 18))
        self.mini_previous.clicked.connect(main_window._prev)
        mini_layout.addWidget(self.mini_previous)

        self.mini_play = HoverButton(self.mini_player)
        self.mini_play.setObjectName("miniPlay")
        self.mini_play.setIcon(ui_icon("play", main_window._theme_colors()["accent_text"]))
        self.mini_play.setIconSize(QtCore.QSize(18, 18))
        self.mini_play.clicked.connect(main_window._toggle_play)
        mini_layout.addWidget(self.mini_play)

        self.mini_next = HoverButton(self.mini_player)
        self.mini_next.setObjectName("miniControl")
        self.mini_next.setIcon(ui_icon("next", main_window._theme_colors()["subtle"]))
        self.mini_next.setIconSize(QtCore.QSize(18, 18))
        self.mini_next.clicked.connect(main_window._next)
        mini_layout.addWidget(self.mini_next)

        self.mini_close = HoverButton(self.mini_player)
        self.mini_close.setObjectName("miniControl")
        self.mini_close.setIcon(ui_icon("close", main_window._theme_colors()["muted"], 18))
        self.mini_close.setIconSize(QtCore.QSize(16, 16))
        self.mini_close.clicked.connect(self.mini_player.hide)
        mini_layout.addWidget(self.mini_close)

        self.mini_geometry_animation = QtCore.QPropertyAnimation(
            self.mini_player, b"geometry", self
        )
        self.mini_geometry_animation.setDuration(220)
        self.mini_geometry_animation.setEasingCurve(QtCore.QEasingCurve.Type.OutCubic)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._position_mini_player()
        columns = max(2, min(5, (self.scroll.viewport().width() - 20) // 204))
        if columns != self._grid_columns:
            self._grid_columns = columns
            self.refresh()

    def _position_mini_player(self):
        if hasattr(self, "mini_player"):
            width = min(520, max(360, self.width() - 80))
            x = (self.width() - width) // 2
            y = self.height() - 94
            self.mini_player.setGeometry(x, y, width, 74)
            self.mini_player.raise_()

    def refresh(self, query=None):
        while self.grid.count():
            item = self.grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        query = self.search.text() if query is None else query
        query = query.strip().casefold()
        tracks = sorted(
            self.main.library.tracks,
            key=lambda track: (0 if track.favorite else 1, -track.added_at),
        )
        visible = [
            track for track in tracks
            if not query or query in f"{track.title} {track.artist}".casefold()
        ]
        columns = max(2, min(5, (self.scroll.viewport().width() - 20) // 204))
        self._grid_columns = columns
        if not visible:
            empty = QtWidgets.QLabel(
                self.main._text("library_empty" if not query else "library_no_results")
            )
            empty.setObjectName("libraryEmpty")
            empty.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
            empty.setWordWrap(True)
            self.grid.addWidget(empty, 0, 0, 1, columns)
        for index, track in enumerate(visible):
            cover = self.main._extract_track_cover(track)
            card = TrackCard(
                track,
                cover,
                self.main._theme_colors()["accent"],
                self.scroll_content,
            )
            card.setCheckable(True)
            card.setChecked(track.id == self.selected_id)
            card.clicked.connect(lambda _checked=False, tid=track.id: self.select_track(tid))
            self.grid.addWidget(card, index // columns, index % columns)
        self.count_label.setText(self.main._format_track_count(len(visible)))

    def select_track(self, tid: str):
        self.selected_id = tid
        track = self.main.tracks_by_id.get(tid)
        if not track:
            return
        if tid not in self.main.playlist_ids:
            self.main.playlist_ids.append(tid)
            self.main._refresh_playlist_list()
        self.main._sync_player_from_playlist(start_tid=tid)
        self.show_mini(track)

    def show_mini(self, track: Track):
        self.mini_title.setText(track.title)
        self.mini_artist.setText(track.artist or self.main._text("unknown_artist"))
        cover = self.main._extract_track_cover(track)
        self._mini_art_has_cover = cover is not None
        if cover:
            self.mini_art.setPixmap(cover.scaled(
                54, 54,
                QtCore.Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                QtCore.Qt.TransformationMode.SmoothTransformation,
            ))
        else:
            self.mini_art.clear()
            self.mini_art.setPixmap(music_note_pixmap(
                30,
                self.main._theme_colors()["accent"],
            ))
        self._position_mini_player()
        if not self.mini_player.isVisible():
            end = self.mini_player.geometry()
            start = QtCore.QRect(end)
            start.translate(0, 14)
            self.mini_player.setGeometry(start)
            self.mini_player.show()
            self.mini_geometry_animation.stop()
            self.mini_geometry_animation.setStartValue(start)
            self.mini_geometry_animation.setEndValue(end)
            self.mini_geometry_animation.start()
        self.mini_player.raise_()
