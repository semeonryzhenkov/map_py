#!/usr/bin/env python3
"""Этап 1: Базовое окно приложения."""

import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Карта - Этап 1")
        self.setGeometry(100, 100, 800, 600)
        cw = QWidget()
        self.setCentralWidget(cw)
        lay = QVBoxLayout()
        cw.setLayout(lay)


def main():
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
