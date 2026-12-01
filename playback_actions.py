from PyQt6 import QtCore, QtWidgets, QtMultimedia

from .config import fmt_time
from .widgets import music_note_pixmap, ui_icon


class PlaybackActionsMixin:
    def _loop_one_changed(self, _state: int):
        self.player.loop_one = self.cbLoopOne.isChecked()

    def _loop_playlist_changed(self, _state: int):
        self.player.loop_playlist = self.cbLoopPlaylist.isChecked()

    def _next(self):
        self.player.next(self.tracks_by_id, auto_play=True)

    def _on_duration(self, ms: int):
        if ms <= 0:
            self.lblDur.setText("0:00")
            self.slider.setMaximum(0)
            return
        self.lblDur.setText(fmt_time(ms))
        self.slider.setMaximum(ms)

    def _on_ended(self):
        # loop one
        if self.cbLoopOne.isChecked() and self.player.playlist:
            self.player.seek(0)
            self.player.play()
            return
        # next track
        if self.player.playlist:
            self.player.next(self.tracks_by_id, auto_play=True)

    def _on_error(self, err: str):
        QtWidgets.QMessageBox.warning(self, self._text("player_error"), err)

    def _on_position(self, ms: int):
        if self._seek_dragging:
            return
        self.slider.setValue(ms)
        self.lblPos.setText(fmt_time(ms))

    def _on_state_changed(self, state: object):
        playing = state == QtMultimedia.QMediaPlayer.PlaybackState.PlayingState
        self._playing = playing
        self.visualizer.set_playing(playing)
        if hasattr(self, "library_page"):
            self.library_page.mini_visualizer.set_playing(playing)
        play_name = "pause" if playing else "play"
        play_color = self._theme_colors()["accent_text"]
        self.tbPlay.setIcon(ui_icon(play_name, play_color, 24))
        if hasattr(self, "library_page"):
            self.library_page.mini_play.setIcon(ui_icon(play_name, play_color))

    def _on_track_changed(self, tid: str):
        t = self.tracks_by_id.get(tid)
        if not t:
            self.lblNowTitle.setText("—")
            self.lblNowArtist.setText(self._text("select_track"))
            self._album_art_has_cover = False
            self.lblAlbumArt.setPixmap(music_note_pixmap(
                66,
                self._theme_colors()["accent"],
            ))
            return
        self.lblNowTitle.setText(t.title)
        self.lblNowArtist.setText(t.artist or self._text("unknown_artist"))
        cover = self._extract_track_cover(t)
        self._album_art_has_cover = cover is not None
        if cover:
            self.lblAlbumArt.setPixmap(cover.scaled(
                132,
                132,
                QtCore.Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                QtCore.Qt.TransformationMode.SmoothTransformation,
            ))
        else:
            self.lblAlbumArt.clear()
            self.lblAlbumArt.setPixmap(music_note_pixmap(
                66,
                self._theme_colors()["accent"],
            ))
        if hasattr(self, "library_page") and self.library_page.selected_id == tid:
            self.library_page.mini_title.setText(t.title)
            self.library_page.mini_artist.setText(t.artist or self._text("unknown_artist"))
        # update selection in playlist
        self._select_playlist_track(tid)
        self.slider.setValue(0)
        self.lblPos.setText("0:00")

    def _play_playlist_item(self, it: QtWidgets.QListWidgetItem):
        tid = it.data(QtCore.Qt.ItemDataRole.UserRole)
        if not tid:
            return
        if tid not in self.playlist_ids:
            return
        self._sync_player_from_playlist(start_tid=tid)
        # After setting start index, play
        self.player.play()

    def _prev(self):
        self.player.previous(self.tracks_by_id, auto_play=True)

    def _seek_end(self):
        self._seek_dragging = False
        val = self.slider.value()
        self.player.seek(val)

    def _seek_start(self):
        self._seek_dragging = True

    def _select_playlist_track(self, tid: str):
        for i in range(self.listPlaylist.count()):
            it = self.listPlaylist.item(i)
            if it.data(QtCore.Qt.ItemDataRole.UserRole) == tid:
                self.listPlaylist.setCurrentRow(i)
                break

    def _sync_player_from_playlist(self, start_tid: str | None = None):
        # Build playlist from self.playlist_ids
        self.player.loop_one = self.cbLoopOne.isChecked()
        self.player.loop_playlist = self.cbLoopPlaylist.isChecked()

        self.player.set_playlist(self.playlist_ids, start_id=start_tid)
        self.player.load_current(self.tracks_by_id)

    def _tick_playing_animation(self):
        state = self.player.state()
        playing = state == QtMultimedia.QMediaPlayer.PlaybackState.PlayingState
        if playing != self._playing:
            self._on_state_changed(state)
        self.visualizer.tick()
        if hasattr(self, "library_page"):
            self.library_page.mini_visualizer.tick()

    def _toggle_play(self):
        st = self.player.state()
        if st == QtMultimedia.QMediaPlayer.PlaybackState.PlayingState:
            self.player.pause()
        else:
            self.player.play()
