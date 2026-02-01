"""
The main entry point.
"""
from PySide6.QtWidgets import QApplication

from app.gui import GUI


if __name__ == "__main__":
    app = QApplication([])

    gui = GUI()
    gui.show()

    exit(app.exec())
