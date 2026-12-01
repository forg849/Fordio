from PyQt6 import QtCore, QtMultimedia

from .library import Track


class Player(QtCore.QObject):

    positionChanged = QtCore.pyqtSignal("qint64")
    durationChanged = QtCore.pyqtSignal("qint64")
    stateChanged = QtCore.pyqtSignal(object)

    trackChanged = QtCore.pyqtSignal(str)
    ended = QtCore.pyqtSignal()
    errorOccured = QtCore.pyqtSignal(str)


    def __init__(self):
        super().__init__()
        self.audio = QtMultimedia.QMediaPlayer()
        # Keep QAudioOutput referenced, otherwise some Qt builds may not route audio correctly.
        self._output = QtMultimedia.QAudioOutput()
        self.audio.setAudioOutput(self._output)


        self.audio.positionChanged.connect(self.positionChanged)
        self.audio.durationChanged.connect(self.durationChanged)
        self.audio.playbackStateChanged.connect(self.stateChanged.emit)
        self.audio.mediaStatusChanged.connect(self._on_media_status)
        self.audio.errorOccurred.connect(self._on_error)

        self.playlist: list[str] = []  # track ids
        self.current_index = -1
        self.loop_one = False
        self.loop_playlist = False

        # For repeat logic
        self._was_playing = False
        self._master_volume = 100
        self._track_gain_db = 0.0
        self._normalization_ceiling_db = 0.0
        self._apply_volume()

    def _on_error(self, _):
        err = self.audio.errorString()
        self.errorOccured.emit(err)

    def _on_media_status(self, status):
        if status == QtMultimedia.QMediaPlayer.MediaStatus.EndOfMedia:
            self.ended.emit()

    def set_playlist(self, track_ids: list[str], start_id: str | None = None):
        self.playlist = list(track_ids)
        if not self.playlist:
            self.current_index = -1
            return
        if start_id and start_id in self.playlist:
            self.current_index = self.playlist.index(start_id)
        else:
            self.current_index = 0

    def load_current(self, tracks_by_id: dict[str, Track]):
        if self.current_index < 0 or self.current_index >= len(self.playlist):
            return
        tid = self.playlist[self.current_index]
        t = tracks_by_id.get(tid)
        if not t:
            return
        track_gain_db = t.gain_db if t.gain_db is not None else 0.0
        normalization_ceiling_db = max(
            (
                candidate.gain_db
                for candidate in tracks_by_id.values()
                if candidate.gain_db is not None
            ),
            default=track_gain_db,
        )
        self._set_normalization_gain(track_gain_db, normalization_ceiling_db)
        url = QtCore.QUrl.fromLocalFile(t.path)

        # Use Qt6/PyQt6 supported API. QMediaContent may be missing in some builds.
        self.audio.setSource(url)

        # Update UI immediately.
        self.trackChanged.emit(tid)

        # If media fails to load, Qt will call _on_error via errorOccurred.
        # Also set up a simple sanity check: if it ends up with an error, we'll show it.
        # (Some backends may report nothing until playback starts.)
        # Keep auto-play behavior in caller.


    def play(self):
        self.audio.play()

    def pause(self):
        self.audio.pause()

    def stop(self):
        self.audio.stop()

    def seek(self, ms: int):
        self.audio.setPosition(ms)

    def set_volume(self, vol: int):
        self._master_volume = max(0, min(100, int(vol)))
        self._apply_volume()


    def volume(self) -> int:
        return self._master_volume

    def _set_normalization_gain(self, gain_db: float, ceiling_db: float):
        self._track_gain_db = gain_db
        self._normalization_ceiling_db = max(gain_db, ceiling_db)
        self._apply_volume()

    def _apply_volume(self):
        relative_gain_db = min(
            0.0,
            self._track_gain_db - self._normalization_ceiling_db,
        )
        normalization = 10 ** (relative_gain_db / 20.0)
        self._output.setVolume(self._master_volume / 100.0 * normalization)


    def position(self) -> int:
        return int(self.audio.position())

    def duration(self) -> int:
        return int(self.audio.duration())

    def state(self):
        # playbackState() returns a Qt enum (PlaybackState). Casting to int may fail
        # depending on PyQt/Qt build.
        return self.audio.playbackState()


    def next(self, tracks_by_id: dict[str, Track], auto_play: bool = True):
        if not self.playlist:
            return
        if self.current_index < 0:
            self.current_index = 0
        else:
            self.current_index += 1
        if self.current_index >= len(self.playlist):
            if self.loop_playlist:
                self.current_index = 0
            else:
                # end
                self.stop()
                return
        self.load_current(tracks_by_id)
        if auto_play:
            self.play()

    def previous(self, tracks_by_id: dict[str, Track], auto_play: bool = True):
        if not self.playlist:
            return
        if self.current_index < 0:
            self.current_index = 0
        else:
            self.current_index -= 1
        if self.current_index < 0:
            if self.loop_playlist:
                self.current_index = len(self.playlist) - 1
            else:
                self.current_index = 0
        self.load_current(tracks_by_id)
        if auto_play:
            self.play()
