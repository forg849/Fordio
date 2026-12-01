import json
import os
import shutil
import subprocess
from dataclasses import asdict, dataclass

from PyQt6 import QtCore

from .config import DATA_DIR, LIB_FILE, _analyze_track_gain


BUILTIN_TRACK_ID = "{d5e827bd-b0aa-4ac7-a53d-b312170716c2}"
BUILTIN_TRACK_FILENAME = "untitled_restless.mp3"
BUILTIN_TRACK_DURATION_MS = 173767
BUILTIN_TRACK_GAIN_DB = -3.47


@dataclass
class Track:
    id: str
    title: str
    artist: str
    filename: str  # stored in data dir
    duration_ms: int = 0
    added_at: float = 0.0
    favorite: bool = False
    gain_db: float | None = None

    @property
    def path(self) -> str:
        return os.path.join(DATA_DIR, "tracks", self.filename)


class Library:
    def __init__(self):
        self.tracks_dir = os.path.join(DATA_DIR, "tracks")
        os.makedirs(self.tracks_dir, exist_ok=True)
        os.makedirs(DATA_DIR, exist_ok=True)
        self.tracks: list[Track] = []
        self._load()
        self._install_builtin_track()

    def _load(self):
        if not os.path.exists(LIB_FILE):
            self.tracks = []
            return
        try:
            with open(LIB_FILE, "r", encoding="utf-8") as f:
                raw = json.load(f)
            tracks = []
            for t in raw.get("tracks", []):
                # На случай старых файлов библиотеки без поля "favorite"
                # и прочих неожиданных/отсутствующих ключей.
                try:
                    tracks.append(Track(
                        id=t["id"],
                        title=t.get("title", ""),
                        artist=t.get("artist", ""),
                        filename=t["filename"],
                        duration_ms=t.get("duration_ms", 0),
                        added_at=t.get("added_at", 0.0),
                        favorite=bool(t.get("favorite", False)),
                        gain_db=(
                            float(t["gain_db"])
                            if t.get("gain_db") is not None
                            else None
                        ),
                    ))
                except Exception:
                    continue
            self.tracks = tracks
        except Exception:
            self.tracks = []

    def _save(self):
        raw = {"tracks": [asdict(t) for t in self.tracks]}
        tmp = LIB_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(raw, f, ensure_ascii=False, indent=2)
        os.replace(tmp, LIB_FILE)

    def _install_builtin_track(self):
        marker_path = os.path.join(DATA_DIR, ".builtin_track_installed")
        asset_path = os.path.join(
            os.path.dirname(__file__), "assets", BUILTIN_TRACK_FILENAME
        )
        if not os.path.isfile(asset_path):
            return

        existing_track = next(
            (track for track in self.tracks if track.id == BUILTIN_TRACK_ID),
            None,
        )
        if os.path.exists(marker_path) and existing_track is None:
            return

        if existing_track is None:
            track_path = os.path.join(self.tracks_dir, BUILTIN_TRACK_FILENAME)
            if not os.path.isfile(track_path):
                shutil.copy2(asset_path, track_path)
            existing_track = Track(
                id=BUILTIN_TRACK_ID,
                title="Restless",
                artist="Untitled",
                filename=BUILTIN_TRACK_FILENAME,
                duration_ms=BUILTIN_TRACK_DURATION_MS,
                added_at=QtCore.QDateTime.currentSecsSinceEpoch(),
                favorite=False,
                gain_db=BUILTIN_TRACK_GAIN_DB,
            )
            self.tracks.append(existing_track)
            self._save()
        elif not os.path.isfile(existing_track.path):
            shutil.copy2(asset_path, existing_track.path)

        cover_asset = os.path.join(
            os.path.dirname(__file__), "assets", "untitled_restless.cover.png"
        )
        cover_path = os.path.splitext(existing_track.path)[0] + ".cover.png"
        if os.path.isfile(cover_asset) and not os.path.isfile(cover_path):
            shutil.copy2(cover_asset, cover_path)

        if not os.path.exists(marker_path):
            with open(marker_path, "w", encoding="utf-8") as marker:
                marker.write("1")

    def normalize_missing_gains(self) -> list[str]:
        failures = []
        changed = False
        for track in self.tracks:
            if track.gain_db is not None:
                continue
            try:
                track.gain_db = _analyze_track_gain(track.path)
            except (OSError, RuntimeError, ValueError, subprocess.SubprocessError):
                failures.append(track.title)
            else:
                changed = True
        if changed:
            self._save()
        return failures

    def add_track_from_file(self, src_path: str) -> Track:
        if not os.path.exists(src_path):
            raise FileNotFoundError(src_path)

        base = os.path.basename(src_path)
        name, ext = os.path.splitext(base)
        ext = ext.lower()
        if ext not in {".mp3", ".wav", ".ogg", ".flac", ".m4a", ".aac", ".wma", ".mp4"}:
            raise ValueError("Unsupported audio format: " + ext)

        # generate id and safe filename
        track_id = QtCore.QUuid.createUuid().toString()
        safe_filename = f"{track_id}{ext}"
        dst_path = os.path.join(self.tracks_dir, safe_filename)

        # copy
        shutil.copy2(src_path, dst_path)

        # title heuristics
        title = name
        artist = ""

        t = Track(
            id=track_id,
            title=title,
            artist=artist,
            filename=safe_filename,
            duration_ms=0,
            added_at=QtCore.QDateTime.currentSecsSinceEpoch(),
            favorite=False,
            gain_db=None,
        )
        self.tracks.append(t)
        self._save()
        return t

    def remove_track(self, track_id: str):
        track = next((x for x in self.tracks if x.id == track_id), None)
        if not track:
            return
        # delete file
        try:
            if os.path.exists(track.path):
                os.remove(track.path)
            cover_path = os.path.splitext(track.path)[0] + ".cover.png"
            if os.path.exists(cover_path):
                os.remove(cover_path)
        except Exception:
            pass
        self.tracks = [x for x in self.tracks if x.id != track_id]
        self._save()

    def toggle_favorite(self, track_id: str) -> bool:
        track = next((x for x in self.tracks if x.id == track_id), None)
        if not track:
            return False
        track.favorite = not track.favorite
        self._save()
        return track.favorite

    def set_favorite(self, track_id: str, value: bool):
        track = next((x for x in self.tracks if x.id == track_id), None)
        if not track:
            return
        track.favorite = bool(value)
        self._save()
