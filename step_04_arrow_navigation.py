#!/usr/bin/env python3
"""Этап 4: Перемещение стрелками."""

import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QLabel
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPainter, QPen, QBrush, QColor


class MapWidget(QWidget):
    MIN_SCALE = 0.1
    MAX_SCALE = 10.0
    SCALE_STEP = 1.2
    MIN_LAT = -90.0
    MAX_LAT = 90.0
    MIN_LON = -180.0
    MAX_LON = 180.0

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
        if val < self.MIN_SCALE:
            val = self.MIN_SCALE
        elif val > self.MAX_SCALE:
            val = self.MAX_SCALE
        self._scl = val
        self.update()

    def zoom_in(self):
        ns = self._scl * self.SCALE_STEP
        if ns <= self.MAX_SCALE:
            self.scl = ns
            return True
        return False

    def zoom_out(self):
        ns = self._scl / self.SCALE_STEP
        if ns >= self.MIN_SCALE:
            self.scl = ns
            return True
        return False

    def set_center(self, lat, lon):
        self.clat = max(self.MIN_LAT, min(self.MAX_LAT, lat))
        self.clon = max(self.MIN_LON, min(self.MAX_LON, lon))
        self.update()

    def move_center(self, dlat, dlon):
        self.set_center(self.clat + dlat, self.clon + dlon)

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
        info_bg = QRectF(10, 10, 250, 80)
        pnt.fillRect(info_bg.toRect(), QColor(255, 255, 255, 200))
        pen = QPen(QColor(0, 0, 0))
        pnt.setPen(pen)
        font = QFont("Arial", 10)
        pnt.setFont(font)
        pnt.drawText(20, 30, f"Центр: {self.clat:.4f}, {self.clon:.4f}")
        pnt.drawText(20, 50, f"Масштаб: {self._scl:.2f}x")
        pnt.drawText(20, 70, f"Стрелки - перемещение")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Карта - Этап 4")
        self.setGeometry(100, 100, 900, 700)
        cw = QWidget()
        self.setCentralWidget(cw)
        lay = QVBoxLayout()
        cw.setLayout(lay)
        self.map_wgt = MapWidget(55.7558, 37.6173, 1.0)
        lay.addWidget(self.map_wgt)
        instr = QLabel("PgUp/PgDown - масштаб, Стрелки - перемещение")
        instr.setAlignment(Qt.AlignCenter)
        lay.addWidget(instr)

    def keyPressEvent(self, ev):
        step = 0.5 / self.map_wgt.scl
        if ev.key() == Qt.Key_PageUp:
            self.map_wgt.zoom_in()
        elif ev.key() == Qt.Key_PageDown:
            self.map_wgt.zoom_out()
        elif ev.key() == Qt.Key_Up:
            self.map_wgt.move_center(step, 0)
        elif ev.key() == Qt.Key_Down:
            self.map_wgt.move_center(-step, 0)
        elif ev.key() == Qt.Key_Left:
            self.map_wgt.move_center(0, -step)
        elif ev.key() == Qt.Key_Right:
            self.map_wgt.move_center(0, step)
        else:
            super().keyPressEvent(ev)


def main():
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
