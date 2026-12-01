import os
import subprocess

from PyQt6 import QtCore, QtGui, QtWidgets, QtMultimedia

from .config import _analyze_track_gain
from .library import Track


class LibraryActionsMixin:
    def _add_music(self):
        file_types = "(*.mp3 *.wav *.ogg *.flac *.m4a *.aac *.wma *.mp4)"
        dlg = QtWidgets.QFileDialog(
            self,
            self._text("choose_music"),
            "",
            f"{self._text('audio_files')} {file_types}",
        )
        dlg.setFileMode(QtWidgets.QFileDialog.FileMode.ExistingFiles)
        dlg.setOption(QtWidgets.QFileDialog.Option.DontUseNativeDialog, True)
        if dlg.exec():
            files = dlg.selectedFiles()
            if not files:
                return
            normalization_failures = []
            for f in files:
                try:
                    t = self.library.add_track_from_file(f)
                    self.tracks_by_id[t.id] = t
                except Exception as e:
                    error = str(e)
                    if error.startswith("Unsupported audio format:"):
                        extension = error.partition(":")[2].strip()
                        error = self._text("unsupported_format").format(extension=extension)
                    message = self._text("add_failed").format(name=os.path.basename(f), error=error)
                    QtWidgets.QMessageBox.warning(self, self._text("add_error_title"), message)
                    continue
                try:
                    t.gain_db = _analyze_track_gain(t.path)
                    self.library._save()
                except (OSError, RuntimeError, ValueError, subprocess.SubprocessError):
                    t.gain_db = None
                    normalization_failures.append(t.title)
            self._refresh_library_list()
            if normalization_failures:
                self._show_normalization_warning(normalization_failures)

    def _add_selected_to_playlist(self):
        tid = self.library_page.selected_id
        if not tid or tid not in self.tracks_by_id:
            return
        if tid in self.playlist_ids:
            return
        current_tid = None
        if 0 <= self.player.current_index < len(self.player.playlist):
            current_tid = self.player.playlist[self.player.current_index]
        was_playing = self.player.state() == QtMultimedia.QMediaPlayer.PlaybackState.PlayingState
        self.playlist_ids.append(tid)
        self._sync_player_from_playlist(start_tid=current_tid or tid)
        if was_playing:
            self.player.play()
        self._refresh_playlist_list()

    def _clear_playlist(self):
        self.playlist_ids = []
        self.player.stop()
        self.player.set_playlist([])
        self.player.current_index = -1
        self.lblNowTitle.setText("—")
        self.lblNowArtist.setText(self._text("select_track"))
        self.slider.setValue(0)
        self.lblPos.setText("0:00")
        self.lblDur.setText("0:00")
        self._refresh_playlist_list()

    def _extract_track_cover(self, track: Track) -> QtGui.QPixmap | None:
        if track.id in self._cover_cache:
            return self._cover_cache[track.id]
        cover_path = os.path.splitext(track.path)[0] + ".cover.png"
        if os.path.isfile(cover_path):
            pixmap = QtGui.QPixmap(cover_path)
            if not pixmap.isNull():
                pixmap = pixmap.scaled(
                    192,
                    192,
                    QtCore.Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                    QtCore.Qt.TransformationMode.SmoothTransformation,
                )
                self._cover_cache[track.id] = pixmap
                return pixmap

        cover_bytes = None
        try:
            from mutagen import File as MutagenFile

            audio = MutagenFile(track.path)
            if audio is None:
                return None

            if hasattr(audio, "pictures") and audio.pictures:
                cover_bytes = audio.pictures[0].data
            elif hasattr(audio, "tags") and audio.tags:
                apics = getattr(audio.tags, "getall", lambda _key: [])("APIC")
                if apics:
                    cover_bytes = apics[0].data
                elif "covr" in audio.tags:
                    covr = audio.tags["covr"]
                    if covr:
                        cover_bytes = bytes(covr[0])
        except Exception:
            return None

        if not cover_bytes:
            return None
        pixmap = QtGui.QPixmap()
        if not pixmap.loadFromData(cover_bytes):
            return None
        pixmap = pixmap.scaled(
            192,
            192,
            QtCore.Qt.AspectRatioMode.KeepAspectRatioByExpanding,
            QtCore.Qt.TransformationMode.SmoothTransformation,
        )
        self._cover_cache[track.id] = pixmap
        return pixmap

    def _filter_library(self, query: str):
        self._refresh_library_list(query)

    def _refresh_library_list(self, query: str | None = None):
        if hasattr(self, "library_page"):
            self.library_page.refresh(query)

    def _refresh_playlist_list(self):
        self.listPlaylist.clear()
        for tid in self.playlist_ids:
            t = self.tracks_by_id.get(tid)
            if not t:
                continue
            artist = (t.artist or "").strip()
            text = f"{t.title}" + (f" — {artist}" if artist else "")
            if t.favorite:
                text = "★ " + text
            it = QtWidgets.QListWidgetItem(text)
            it.setData(QtCore.Qt.ItemDataRole.UserRole, tid)
            self.listPlaylist.addItem(it)
        if self.listPlaylist.count() == 0:
            empty = QtWidgets.QListWidgetItem(self._text("playlist_empty"))
            empty.setTextAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
            empty.setFlags(QtCore.Qt.ItemFlag.NoItemFlags)
            self.listPlaylist.addItem(empty)

    def _remove_selected(self):
        tid = self.library_page.selected_id
        if not tid:
            return
        ids = [tid]
        dialog = QtWidgets.QMessageBox(self)
        dialog.setWindowTitle(self._text("remove_title"))
        dialog.setText(self._text("remove_confirm").format(count=len(ids)))
        remove_button = dialog.addButton(
            self._text("yes"),
            QtWidgets.QMessageBox.ButtonRole.AcceptRole,
        )
        dialog.addButton(self._text("no"), QtWidgets.QMessageBox.ButtonRole.RejectRole)
        dialog.exec()
        if dialog.clickedButton() != remove_button:
            return

        for tid in ids:
            try:
                self.library.remove_track(tid)
                self.tracks_by_id.pop(tid, None)
            except Exception:
                pass
        if self.library_page.selected_id in ids:
            self.library_page.selected_id = None
            self.library_page.mini_player.hide()
            self.library_page.refresh()

        # also remove from playlist
        self.playlist_ids = [x for x in self.playlist_ids if x in self.tracks_by_id]
        self._sync_player_from_playlist()
        self._refresh_library_list()
        self._refresh_playlist_list()

    def _shuffle_playlist(self):
        import random as _random
        _random.shuffle(self.playlist_ids)
        # try to keep current track as start
        current_tid = None
        if 0 <= self.player.current_index < len(self.player.playlist):
            current_tid = self.player.playlist[self.player.current_index]
        self._sync_player_from_playlist(start_tid=current_tid)
        self._refresh_playlist_list()

    def _toggle_favorite_selected(self):
        tid = self.library_page.selected_id
        if not tid:
            return
        if tid in self.tracks_by_id:
            new_val = self.library.toggle_favorite(tid)
            self.tracks_by_id[tid].favorite = new_val
        self._refresh_library_list()
