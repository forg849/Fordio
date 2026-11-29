import json
import os
import shutil
import subprocess
from dataclasses import asdict, dataclass

from PyQt6 import QtCore

from .config import DATA_DIR, LIB_FILE, _analyze_track_gain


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
