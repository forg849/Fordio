import sys
import traceback
from pathlib import Path

from PyQt6 import QtCore, QtWidgets

if __package__:
    from .config import AppSettings, TEXTS
    from .main_window import MainWindow
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from fordio_app.config import AppSettings, TEXTS
    from fordio_app.main_window import MainWindow


def main():
    # Qt HighDPI
    # Некоторые версии PyQt6/Qt могут не иметь этих enum-значений
    try:
        QtWidgets.QApplication.setAttribute(QtCore.Qt.ApplicationAttribute.AA_EnableHighDpiScaling, True)
        QtWidgets.QApplication.setAttribute(QtCore.Qt.ApplicationAttribute.AA_UseHighDpiPixmaps, True)
    except Exception:
        pass

    app = QtWidgets.QApplication(sys.argv)
    app.setStyle("Fusion")
    win = MainWindow()
    win.show()
    sys.exit(app.exec())


def run():
    try:
        main()
    except Exception:
        traceback.print_exc()
        settings = AppSettings()
        language = settings.language
        title = TEXTS[language]["crash_title"]
        message = TEXTS[language]["crash_message"].format(error=traceback.format_exc())
        QtWidgets.QMessageBox.critical(None, title, message)


if __name__ == "__main__":
    run()
