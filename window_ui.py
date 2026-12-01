from PyQt6 import QtCore, QtWidgets

from .library_page import LibraryPage
from .widgets import (
    AnimatedButton,
    HoverButton,
    SeasonalDecorations,
    VisualizerBars,
    fordio_logo_pixmap,
    music_note_pixmap,
    ui_icon,
)


class WindowUIMixin:
    def _build_ui(self):
        cw = QtWidgets.QWidget()
        cw.setObjectName("root")
        self.setCentralWidget(cw)

        shell = QtWidgets.QHBoxLayout(cw)
        shell.setContentsMargins(12, 12, 12, 12)
        shell.setSpacing(12)

        sidebar = QtWidgets.QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(196)
        sidebar_layout = QtWidgets.QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(14, 22, 14, 16)
        sidebar_layout.setSpacing(9)

        brand = QtWidgets.QHBoxLayout()
        brand.setContentsMargins(2, 0, 2, 0)
        brand.setSpacing(9)
        self.brand_icon = QtWidgets.QLabel()
        self.brand_icon.setObjectName("brandIcon")
        self.brand_icon.setFixedSize(38, 38)
        self.brand_icon.setPixmap(
            fordio_logo_pixmap(38, self._theme_colors()["accent"], self._theme_colors()["accent_text"])
        )
        brand.addWidget(self.brand_icon)

        logo = QtWidgets.QLabel("FORDIO")
        logo.setObjectName("appTitle")
        brand.addWidget(logo)
        brand.addStretch(1)
        sidebar_layout.addLayout(brand)
        sidebar_layout.addSpacing(8)

        header_divider = QtWidgets.QFrame()
        header_divider.setObjectName("sidebarDivider")
        header_divider.setFixedHeight(1)
        sidebar_layout.addWidget(header_divider)
        sidebar_layout.addSpacing(8)

        self.nav_group = QtWidgets.QButtonGroup(self)
        self.nav_group.setExclusive(True)
        self.home_button = self._register_text(AnimatedButton(), "home")
        self.home_button.setObjectName("navButton")
        self.home_button.setIcon(ui_icon("home", self._theme_colors()["muted"]))
        self.home_button.setIconSize(QtCore.QSize(18, 18))
        self.home_button.setCheckable(True)
        self.home_button.setChecked(True)
        self.home_button.clicked.connect(lambda: self._navigate_to("home"))
        self.nav_group.addButton(self.home_button)
        sidebar_layout.addWidget(self.home_button)

        self.library_button = self._register_text(AnimatedButton(), "library")
        self.library_button.setObjectName("navButton")
        self.library_button.setIcon(ui_icon("library", self._theme_colors()["muted"]))
        self.library_button.setIconSize(QtCore.QSize(18, 18))
        self.library_button.setCheckable(True)
        self.library_button.clicked.connect(self._open_library)
        self.nav_group.addButton(self.library_button)
        sidebar_layout.addWidget(self.library_button)

        sidebar_layout.addStretch(1)
        settings_divider = QtWidgets.QFrame()
        settings_divider.setObjectName("sidebarDivider")
        settings_divider.setFixedHeight(1)
        sidebar_layout.addWidget(settings_divider)
        sidebar_layout.addSpacing(8)
        self.settings_button = self._register_text(AnimatedButton(), "settings")
        self.settings_button.setObjectName("navButton")
        self.settings_button.setIcon(ui_icon("settings", self._theme_colors()["muted"]))
        self.settings_button.setIconSize(QtCore.QSize(18, 18))
        self.settings_button.setCheckable(True)
        self.settings_button.clicked.connect(self._open_settings)
        self.nav_group.addButton(self.settings_button)
        sidebar_layout.addWidget(self.settings_button)
        shell.addWidget(sidebar)

        self.pages = QtWidgets.QStackedWidget()
        self.pages.setObjectName("pageStack")
        shell.addWidget(self.pages, 1)

        home_page = QtWidgets.QWidget()
        home_page.setObjectName("homePage")
        layout = QtWidgets.QVBoxLayout(home_page)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(18)

        top = QtWidgets.QHBoxLayout()
        top.setSpacing(12)
        layout.addLayout(top)

        heading = self._register_text(QtWidgets.QLabel(), "home")
        heading.setObjectName("pageTitle")
        subtitle = self._register_text(QtWidgets.QLabel(), "subtitle")
        subtitle.setObjectName("mutedLabel")
        heading_layout = QtWidgets.QVBoxLayout()
        heading_layout.setSpacing(2)
        heading_layout.addWidget(heading)
        heading_layout.addWidget(subtitle)
        top.addLayout(heading_layout)
        top.addStretch(1)

        grid = QtWidgets.QHBoxLayout()
        grid.setSpacing(16)
        layout.addLayout(grid, 1)

        right = QtWidgets.QVBoxLayout()
        right.setSpacing(14)
        grid.addLayout(right, 7)

        now = self._register_text(QtWidgets.QGroupBox(), "now_playing")
        now_layout = QtWidgets.QVBoxLayout(now)
        now_layout.setSpacing(9)

        track_info = QtWidgets.QHBoxLayout()
        track_info.setSpacing(16)
        cover_column = QtWidgets.QVBoxLayout()
        cover_column.setSpacing(6)

        cover_caption = self._register_text(QtWidgets.QLabel(), "cover_art")
        cover_caption.setObjectName("coverCaption")
        cover_column.addWidget(cover_caption)

        self.cover_frame = QtWidgets.QFrame()
        self.cover_frame.setObjectName("albumArtFrame")
        self.cover_frame.setFixedSize(148, 148)
        cover_frame_layout = QtWidgets.QVBoxLayout(self.cover_frame)
        cover_frame_layout.setContentsMargins(8, 8, 8, 8)
        cover_frame_layout.setSpacing(0)

        self.lblAlbumArt = QtWidgets.QLabel()
        self.lblAlbumArt.setObjectName("albumArt")
        self.lblAlbumArt.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.lblAlbumArt.setFixedSize(132, 132)
        self.lblAlbumArt.setScaledContents(True)
        self.lblAlbumArt.setPixmap(music_note_pixmap(66, self._theme_colors()["accent"]))
        cover_frame_layout.addWidget(self.lblAlbumArt)

        cover_column.addWidget(
            self.cover_frame, 0, QtCore.Qt.AlignmentFlag.AlignCenter
        )
        cover_footer = QtWidgets.QLabel("FORDIO  •  PLAYER")
        cover_footer.setObjectName("coverFooter")
        cover_footer.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        cover_column.addWidget(cover_footer)
        track_info.addLayout(cover_column)

        track_text = QtWidgets.QVBoxLayout()
        track_text.addStretch(1)
        self.lblNowTitle = QtWidgets.QLabel("—")
        self.lblNowTitle.setObjectName("trackTitle")
        self.lblNowTitle.setWordWrap(True)
        track_text.addWidget(self.lblNowTitle)

        self.lblNowArtist = QtWidgets.QLabel("")
        self.lblNowArtist.setObjectName("trackArtist")
        self.lblNowArtist.setText(self._text("select_track"))
        track_text.addWidget(self.lblNowArtist)
        track_text.addStretch(1)
        track_info.addLayout(track_text, 1)
        now_layout.addLayout(track_info)

        self._now_layout = now_layout
        self.visualizer = VisualizerBars(bars=22, segments=8)
        now_layout.addWidget(self.visualizer)

        controls = QtWidgets.QHBoxLayout()
        controls.addStretch(1)
        now_layout.addLayout(controls)

        btn_previous = HoverButton()
        btn_previous.setIcon(ui_icon("previous", self._theme_colors()["subtle"]))
        btn_previous.setIconSize(QtCore.QSize(18, 18))
        btn_previous.clicked.connect(self._prev)
        controls.addWidget(btn_previous)
        self.tbPrevious = btn_previous

        btn_play = HoverButton()
        btn_play.setIcon(ui_icon("play", self._theme_colors()["accent_text"], 24))
        btn_play.setIconSize(QtCore.QSize(22, 22))
        btn_play.setObjectName("playButton")
        btn_play.clicked.connect(self._toggle_play)
        self.tbPlay = btn_play
        controls.addWidget(btn_play)

        btn_next = HoverButton()
        btn_next.setIcon(ui_icon("next", self._theme_colors()["subtle"]))
        btn_next.setIconSize(QtCore.QSize(18, 18))
        btn_next.clicked.connect(self._next)
        controls.addWidget(btn_next)
        self.tbNext = btn_next
        controls.addStretch(1)

        repeat_controls = QtWidgets.QHBoxLayout()
        repeat_controls.addStretch(1)
        now_layout.addLayout(repeat_controls)

        self.cbLoopOne = self._register_text(QtWidgets.QCheckBox(), "loop_track")
        self.cbLoopOne.stateChanged.connect(self._loop_one_changed)
        repeat_controls.addWidget(self.cbLoopOne)

        self.cbLoopPlaylist = self._register_text(QtWidgets.QCheckBox(), "loop_playlist")
        self.cbLoopPlaylist.stateChanged.connect(self._loop_playlist_changed)
        repeat_controls.addWidget(self.cbLoopPlaylist)
        repeat_controls.addStretch(1)

        timeline = QtWidgets.QVBoxLayout()
        now_layout.addLayout(timeline)

        time_row = QtWidgets.QHBoxLayout()
        timeline.addLayout(time_row)

        self.lblPos = QtWidgets.QLabel("0:00")
        self.lblPos.setObjectName("mutedLabel")
        time_row.addWidget(self.lblPos)

        self.slider = QtWidgets.QSlider(QtCore.Qt.Orientation.Horizontal)
        self.slider.setMinimum(0)
        self.slider.setMaximum(0)
        self.slider.setSingleStep(1000)
        self.slider.sliderPressed.connect(self._seek_start)
        self.slider.sliderReleased.connect(self._seek_end)
        timeline.addWidget(self.slider, 1)

        self.lblDur = QtWidgets.QLabel("0:00")
        self.lblDur.setObjectName("mutedLabel")
        time_row.addWidget(self.lblDur)

        volume_row = QtWidgets.QHBoxLayout()
        timeline.addLayout(volume_row)

        volume_label = self._register_text(QtWidgets.QLabel(), "volume")
        volume_label.setObjectName("mutedLabel")
        volume_row.addWidget(volume_label)

        self.volSlider = QtWidgets.QSlider(QtCore.Qt.Orientation.Horizontal)
        self.volSlider.setMinimum(0)
        self.volSlider.setMaximum(100)
        self.volSlider.setValue(self.player.volume())
        self.volSlider.valueChanged.connect(self.player.set_volume)
        volume_row.addWidget(self.volSlider, 1)

        try:
            self.player.set_volume(self.volSlider.value())
        except Exception:
            pass

        playlist_box = self._register_text(QtWidgets.QGroupBox(), "playlist")
        playlist_layout = QtWidgets.QVBoxLayout(playlist_box)
        playlist_layout.setSpacing(10)

        self.listPlaylist = QtWidgets.QListWidget()
        self.listPlaylist.setSelectionMode(QtWidgets.QAbstractItemView.SelectionMode.SingleSelection)
        self.listPlaylist.itemDoubleClicked.connect(self._play_playlist_item)
        playlist_layout.addWidget(self.listPlaylist, 1)

        playlist_buttons = QtWidgets.QHBoxLayout()
        playlist_layout.addLayout(playlist_buttons)

        btn_add_to_playlist = self._register_text(AnimatedButton(), "add_to_playlist")
        btn_add_to_playlist.clicked.connect(self._add_selected_to_playlist)
        playlist_buttons.addWidget(btn_add_to_playlist)

        btn_clear = self._register_text(AnimatedButton(), "clear")
        btn_clear.clicked.connect(self._clear_playlist)
        playlist_buttons.addWidget(btn_clear)

        btn_shuffle = self._register_text(AnimatedButton(), "shuffle")
        btn_shuffle.clicked.connect(self._shuffle_playlist)
        playlist_buttons.addWidget(btn_shuffle)

        right.addWidget(now, 3)
        right.addWidget(playlist_box, 2)

        self._seek_dragging = False
        self._seek_value = 0
        self.pages.addWidget(home_page)
        self.library_page = LibraryPage(self)
        self.pages.addWidget(self.library_page)
        self.settings_page = QtWidgets.QWidget()
        self.settings_page.setObjectName("settingsPage")
        settings_layout = QtWidgets.QVBoxLayout(self.settings_page)
        settings_layout.setContentsMargins(20, 16, 20, 20)
        settings_layout.setSpacing(12)
        self.pages.addWidget(self.settings_page)
        self._build_settings_page()
        self._pages_by_name = {
            "home": home_page,
            "library": self.library_page,
            "settings": self.settings_page,
        }
        self._page_animation = None
        self._page_animation_widget = None
        self._page_animation_end = None
        self.pages.setCurrentWidget(home_page)
        self.seasonal_decorations = SeasonalDecorations(now)
        self.seasonal_decorations.raise_()
