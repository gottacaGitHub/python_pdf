import sys

from PyQt5.QtWidgets import QApplication

from app.gui.main_window import MainWindow
from app.helpers.logger import setup_logging


def main():
    setup_logging()

    app = QApplication(sys.argv)
    app.setStyle('Fusion')

    window = MainWindow()
    window.show()

    sys.exit(app.exec_())


if __name__ == '__main__':
    main()