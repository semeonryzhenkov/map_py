#!/usr/bin/env python3
"""Этап 2: Виджет карты с отрисовкой."""

import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPainter, QPen, QBrush, QColor


class MapWidget(QWidget):
    def __init__(self, clat=0.0, clon=0.0, scl=1.0, parent=None):
        super().__init__(parent)
        self.clat = clat
        self.clon = clon
        self._scl = scl
        self.setMinimumSize(800, 600)

    @property
    def scl(self):
        return self._scl

    @scl.setter
    def scl(self, val):
        if val < 0.1:
            val = 0.1
        elif val > 10.0:
            val = 10.0
        self._scl = val
        self.update()

    def paintEvent(self, event):
        pnt = QPainter(self)
        pnt.setRenderHint(QPainter.Antialiasing)
        w = self.width()
        h = self.height()
        pen = QPen(QColor(200, 200, 200), 1)
        pnt.setPen(pen)
        gs = max(20, min(200, int(50 * self._scl)))
        for x in range(0, w, gs):
            pnt.drawLine(x, 0, x, h)
        for y in range(0, h, gs):
            pnt.drawLine(0, y, w, y)
        cx = w // 2
        cy = h // 2
        pen = QPen(QColor(255, 0, 0), 2)
        pnt.setPen(pen)
        pnt.setBrush(QBrush(QColor(255, 0, 0, 100)))
        pnt.drawEllipse(cx - 8, cy - 8, 16, 16)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Карта - Этап 2")
        self.setGeometry(100, 100, 900, 700)
        cw = QWidget()
        self.setCentralWidget(cw)
        lay = QVBoxLayout()
        cw.setLayout(lay)
        self.map_wgt = MapWidget(55.7558, 37.6173, 1.0)
        lay.addWidget(self.map_wgt)


def main():
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
