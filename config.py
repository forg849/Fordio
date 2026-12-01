import json
import math
import os
import re
import shutil
import subprocess
import sys


def _get_base_dir() -> str:
    """Возвращает папку, в которой нужно хранить данные приложения.

    - В обычном запуске .py — это папка со скриптом (как и раньше).
    - В собранном PyInstaller .exe (особенно --onefile) __file__ указывает
      во временную папку распаковки, которая создаётся заново при каждом
      запуске и удаляется после закрытия программы. Поэтому для .exe берём
      папку, где лежит сам исполняемый файл — она постоянна между запусками.
    """
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


APP_NAME = "Fordio"


BASE_DIR = _get_base_dir()


DATA_DIR = os.path.join(BASE_DIR, "fordio_data")


LIB_FILE = os.path.join(DATA_DIR, "library.json")


SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")


LOUDNESS_TARGET_LUFS = -16.0


TRUE_PEAK_LIMIT_DB = -1.5


LANGUAGES = ("en", "ru")


THEME_IDS = ("graphite", "coal", "dimka", "paper", "halloween", "christmas", "system")


TEXTS = {
    "en": {
        "subtitle": "Your music, all in one place",
        "home": "Home",
        "settings": "Settings",
        "library": "Library",
        "playlist_empty": "Your queue is empty. Choose a track from your library.",
        "library_empty": "Your library is empty. Add music to get started.",
        "library_no_results": "No tracks match your search.",
        "add_music": "＋  Add music",
        "search": "Search by title or artist",
        "favorites": "★ Favorites",
        "favorites_tooltip": "Add or remove selected tracks from favorites",
        "remove_selected": "Remove selected",
        "now_playing": "Now playing",
        "cover_art": "ALBUM ART",
        "select_track": "Choose a track from your library",
        "loop_track": "Repeat track",
        "loop_playlist": "Repeat playlist",
        "volume": "Volume",
        "playlist": "Playlist",
        "add_to_playlist": "Add to playlist",
        "clear": "Clear",
        "shuffle": "Shuffle",
        "settings_title": "Settings",
        "settings_intro": "Set the language and look that suit you.",
        "appearance": "Appearance",
        "theme_help": "Choose a color theme. Your choice is saved for next time.",
        "language": "Interface language",
        "language_help": "Choose the language used throughout Fordio.",
        "done": "Done",
        "add_error_title": "Could not add music",
        "english": "English",
        "russian": "Русский",
        "theme_graphite": "Graphite",
        "theme_coal": "Coal",
        "theme_dimka": "Dimka",
        "theme_paper": "Paper",
        "theme_halloween": "Halloween",
        "theme_christmas": "Christmas",
        "theme_system": "System",
        "choose_music": "Choose music",
        "audio_files": "Audio files",
        "add_failed": "Could not add {name}:\n\n{error}",
        "unsupported_format": "Unsupported audio format: {extension}",
        "remove_title": "Remove tracks",
        "remove_confirm": "Remove {count} selected track(s)?",
        "yes": "Remove",
        "no": "Cancel",
        "player_error": "Player error",
        "normalization_warning_title": "Volume normalization",
        "normalization_warning": (
            "Automatic volume matching could not analyze these tracks. "
            "Their playback volume may differ:\n{tracks}\n\n"
            "Make sure FFmpeg is installed and available on PATH."
        ),
        "unknown_artist": "Unknown artist",
        "track": "track",
        "tracks": "tracks",
        "settings_load_error": "Could not read settings. Default settings will be used.\n\n{error}",
        "settings_save_error": "Could not save settings.\n\n{error}",
        "crash_title": "Fordio crashed",
        "crash_message": "The app could not start.\n\n{error}",
    },
    "ru": {
        "subtitle": "Ваша музыка — в одном месте",
        "home": "Главная",
        "settings": "Настройки",
        "library": "Медиатека",
        "playlist_empty": "Очередь пуста. Выберите трек в медиатеке.",
        "library_empty": "В медиатеке пока пусто. Добавьте музыку, чтобы начать.",
        "library_no_results": "По запросу ничего не найдено.",
        "add_music": "＋  Добавить музыку",
        "search": "Поиск по названию или исполнителю",
        "favorites": "★ Избранное",
        "favorites_tooltip": "Добавить или убрать выбранные треки из избранного",
        "remove_selected": "Удалить выбранное",
        "now_playing": "Сейчас играет",
        "cover_art": "ОБЛОЖКА ТРЕКА",
        "select_track": "Выберите трек из медиатеки",
        "loop_track": "Повторять трек",
        "loop_playlist": "Повторять плейлист",
        "volume": "Громкость",
        "playlist": "Плейлист",
        "add_to_playlist": "Добавить в плейлист",
        "clear": "Очистить",
        "shuffle": "Перемешать",
        "settings_title": "Настройки",
        "settings_intro": "Выберите язык и оформление по своему вкусу.",
        "appearance": "Оформление",
        "theme_help": "Выберите цветовую тему. Настройка сохранится для следующего запуска.",
        "language": "Язык интерфейса",
        "language_help": "Выберите язык интерфейса Fordio.",
        "done": "Готово",
        "add_error_title": "Ошибка добавления",
        "english": "English",
        "russian": "Русский",
        "theme_graphite": "Графит",
        "theme_coal": "Уголь",
        "theme_dimka": "Димка",
        "theme_paper": "Бумага",
        "theme_halloween": "Хэллоуин",
        "theme_christmas": "Новогодняя",
        "theme_system": "Как в системе",
        "choose_music": "Выберите музыку",
        "audio_files": "Аудиофайлы",
        "add_failed": "Не удалось добавить {name}:\n\n{error}",
        "unsupported_format": "Формат аудио не поддерживается: {extension}",
        "remove_title": "Удаление треков",
        "remove_confirm": "Удалить выбранные треки ({count})?",
        "yes": "Удалить",
        "no": "Отмена",
        "player_error": "Ошибка плеера",
        "normalization_warning_title": "Выравнивание громкости",
        "normalization_warning": (
            "Не удалось автоматически проанализировать громкость этих треков. "
            "Их громкость может отличаться:\n{tracks}\n\n"
            "Проверьте, что FFmpeg установлен и доступен в PATH."
        ),
        "unknown_artist": "Неизвестный исполнитель",
        "track": "трек",
        "tracks": "треков",
        "track_one": "трек",
        "track_few": "трека",
        "track_many": "треков",
        "settings_load_error": "Не удалось прочитать настройки. Будут использованы стандартные.\n\n{error}",
        "settings_save_error": "Не удалось сохранить настройки.\n\n{error}",
        "crash_title": "Ошибка Fordio",
        "crash_message": "Не удалось запустить приложение.\n\n{error}",
    },
}


THEMES = {
    "graphite": {
        "window": "#0d1118", "panel": "#151c26", "field": "#101720",
        "border": "#283444", "text": "#f0f3f8", "subtle": "#b7c1d0",
        "muted": "#8491a4", "accent": "#78a9fa", "accent_hover": "#97bdff",
        "accent_text": "#101a2a", "selected": "#222f41", "selected_text": "#e6efff",
    },
    "coal": {
        "window": "#151515", "panel": "#1e1e1e", "field": "#181818",
        "border": "#363636", "text": "#eeeeee", "subtle": "#c4c4c4",
        "muted": "#929292", "accent": "#c8cdd4", "accent_hover": "#e1e4e9",
        "accent_text": "#202020", "selected": "#303238", "selected_text": "#f4f4f4",
    },
    "dimka": {
        "window": "#191720", "panel": "#221f2b", "field": "#1c1924",
        "border": "#393342", "text": "#f0edf5", "subtle": "#c8c0d3",
        "muted": "#968da2", "accent": "#c1a6ed", "accent_hover": "#d2bbf6",
        "accent_text": "#281e34", "selected": "#393044", "selected_text": "#eee4ff",
    },
    "paper": {
        "window": "#f0eee8", "panel": "#fbfaf7", "field": "#ffffff",
        "border": "#d8d4ca", "text": "#292a28", "subtle": "#50524d",
        "muted": "#777a72", "accent": "#8c6748", "accent_hover": "#a37b58",
        "accent_text": "#ffffff", "selected": "#e9ded0", "selected_text": "#342719",
    },
    "halloween": {
        "window": "#11121a", "panel": "#191a25", "field": "#14151f",
        "border": "#2d2e3a", "text": "#f4f4f7", "subtle": "#bfc0cc",
        "muted": "#898b9d", "accent": "#ff8a4c", "accent_hover": "#ffab78",
        "accent_text": "#25140c", "selected": "#29232c", "selected_text": "#fff0e7",
    },
    "christmas": {
        "window": "#121914", "panel": "#1b241d", "field": "#151d17",
        "border": "#34473a", "text": "#f1f3eb", "subtle": "#c7d2c7",
        "muted": "#91a195", "accent": "#c9525a", "accent_hover": "#dda65e",
        "accent_text": "#fff7ee", "selected": "#293b30", "selected_text": "#f6e8d9",
    },
}


def _analyze_track_gain(path: str) -> float:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise FileNotFoundError("FFmpeg was not found on PATH")

    result = subprocess.run(
        [
            ffmpeg,
            "-hide_banner",
            "-nostats",
            "-i",
            path,
            "-map",
            "0:a:0",
            "-vn",
            "-af",
            f"loudnorm=I={LOUDNESS_TARGET_LUFS}:TP={TRUE_PEAK_LIMIT_DB}:LRA=11:print_format=json",
            "-f",
            "null",
            "-",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=300,
        check=False,
    )
    if result.returncode:
        details = result.stderr.strip()[-500:]
        raise RuntimeError(details or "FFmpeg loudness analysis failed")

    report_match = re.search(r'\{\s*"input_i".*?\}', result.stderr, re.DOTALL)
    if not report_match:
        raise RuntimeError("FFmpeg did not return loudness measurements")

    try:
        report = json.loads(report_match.group())
        integrated_lufs = float(report["input_i"])
        true_peak_db = float(report["input_tp"])
    except (KeyError, ValueError) as error:
        raise RuntimeError("FFmpeg returned invalid loudness measurements") from error
    if not math.isfinite(integrated_lufs) or not math.isfinite(true_peak_db):
        raise RuntimeError("FFmpeg returned non-finite loudness measurements")

    loudness_gain = LOUDNESS_TARGET_LUFS - integrated_lufs
    peak_limited_gain = TRUE_PEAK_LIMIT_DB - true_peak_db
    return min(loudness_gain, peak_limited_gain)


class AppSettings:
    def __init__(self):
        self.language = "en"
        self.theme = "graphite"
        self.load_error: str | None = None

        if not os.path.exists(SETTINGS_FILE):
            return
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as file:
                saved = json.load(file)
        except (OSError, json.JSONDecodeError) as error:
            self.load_error = str(error)
            return

        if not isinstance(saved, dict):
            self.load_error = "The settings file must contain a JSON object."
            return
        language = saved.get("language")
        if language in LANGUAGES:
            self.language = language
        elif "language" in saved:
            self.load_error = f"Unknown language setting: {language!r}"

        theme = saved.get("theme")
        if theme in THEME_IDS:
            self.theme = theme
        elif "theme" in saved:
            self.load_error = f"Unknown theme setting: {theme!r}"

    def save(self):
        os.makedirs(DATA_DIR, exist_ok=True)
        temporary_file = SETTINGS_FILE + ".tmp"
        with open(temporary_file, "w", encoding="utf-8") as file:
            json.dump(
                {"language": self.language, "theme": self.theme},
                file,
                ensure_ascii=False,
                indent=2,
            )
        os.replace(temporary_file, SETTINGS_FILE)


def fmt_time(ms: int) -> str:
    if ms < 0:
        ms = 0
    s = ms // 1000
    m, sec = divmod(s, 60)
    h, m2 = divmod(m, 60)
    if h > 0:
        return f"{h:d}:{m2:02d}:{sec:02d}"
    return f"{m:d}:{sec:02d}"
