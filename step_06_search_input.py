#!/usr/bin/env python3
"""Этап 6: Поиск объекта."""

import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QLineEdit
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPainter, QPen, QBrush, QColor, QPalette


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
        self.is_dark = False
        self.mkr_lat = None
        self.mkr_lon = None
        self.setBackgroundColors()
        self.setMinimumSize(800, 600)

    def setBackgroundColors(self):
        self.setAutoFillBackground(True)
        pal = self.palette()
        if self.is_dark:
            pal.setColor(QPalette.Window, QColor(40, 40, 40))
        else:
            pal.setColor(QPalette.Window, QColor(240, 248, 255))
        self.setPalette(pal)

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

    def toggle_theme(self):
        self.is_dark = not self.is_dark
        self.setBackgroundColors()
        self.update()

    def set_marker(self, lat, lon):
        self.mkr_lat = lat
        self.mkr_lon = lon
        self.update()

    def clear_marker(self):
        self.mkr_lat = None
        self.mkr_lon = None
        self.update()

    def coords_to_pixel(self, lat, lon):
        w = self.width()
        h = self.height()
        scale_factor = 360.0 / (w * self._scl)
        px = w / 2 + (lon - self.clon) / scale_factor
        lat_factor = 180.0 / (h * self._scl)
        py = h / 2 - (lat - self.clat) / lat_factor
        return int(px), int(py)

    def paintEvent(self, event):
        pnt = QPainter(self)
        pnt.setRenderHint(QPainter.Antialiasing)
        w = self.width()
        h = self.height()
        if self.is_dark:
            pen = QPen(QColor(80, 80, 80), 1)
        else:
            pen = QPen(QColor(200, 200, 200), 1)
        pnt.setPen(pen)
        gs = max(20, min(200, int(50 * self._scl)))
        for x in range(0, w, gs):
            pnt.drawLine(x, 0, x, h)
        for y in range(0, h, gs):
            pnt.drawLine(0, y, w, y)
        cx = w // 2
        cy = h // 2
        if self.is_dark:
            pen = QPen(QColor(255, 100, 100), 2)
            brush = QBrush(QColor(255, 100, 100, 100))
        else:
            pen = QPen(QColor(255, 0, 0), 2)
            brush = QBrush(QColor(255, 0, 0, 100))
        pnt.setPen(pen)
        pnt.setBrush(brush)
        pnt.drawEllipse(cx - 8, cy - 8, 16, 16)
        if self.mkr_lat is not None and self.mkr_lon is not None:
            px, py = self.coords_to_pixel(self.mkr_lat, self.mkr_lon)
            if self.is_dark:
                pen = QPen(QColor(100, 200, 255), 3)
                brush = QBrush(QColor(100, 200, 255, 150))
            else:
                pen = QPen(QColor(0, 100, 255), 3)
                brush = QBrush(QColor(0, 100, 255, 150))
            pnt.setPen(pen)
            pnt.setBrush(brush)
            pnt.drawEllipse(px - 10, py - 10, 20, 20)
            pnt.drawLine(px, py - 20, px, py)
        if self.is_dark:
            bg = QColor(60, 60, 60, 220)
            fg = QColor(255, 255, 255)
        else:
            bg = QColor(255, 255, 255, 200)
            fg = QColor(0, 0, 0)
        info_bg = QRectF(10, 10, 250, 100)
        pnt.fillRect(info_bg.toRect(), bg)
        pen = QPen(fg)
        pnt.setPen(pen)
        font = QFont("Arial", 10)
        pnt.setFont(font)
        pnt.drawText(20, 30, f"Центр: {self.clat:.4f}, {self.clon:.4f}")
        pnt.drawText(20, 50, f"Масштаб: {self._scl:.2f}x")
        pnt.drawText(20, 70, f"Тема: {'Тёмная' if self.is_dark else 'Светлая'}")
        if self.mkr_lat is not None:
            pnt.drawText(20, 90, f"Метка: {self.mkr_lat:.4f}, {self.mkr_lon:.4f}")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Карта - Этап 6")
        self.setGeometry(100, 100, 1000, 800)
        cw = QWidget()
        self.setCentralWidget(cw)
        lay = QVBoxLayout()
        cw.setLayout(lay)
        top_lay = QHBoxLayout()
        self.search_inp = QLineEdit()
        self.search_inp.setPlaceholderText("Введите адрес или объект...")
        self.search_btn = QPushButton("Искать")
        self.search_btn.clicked.connect(self.do_search)
        self.search_inp.returnPressed.connect(self.do_search)
        top_lay.addWidget(self.search_inp)
        top_lay.addWidget(self.search_btn)
        lay.addLayout(top_lay)
        ctrl_lay = QHBoxLayout()
        self.theme_btn = QPushButton("Тёмная тема")
        self.theme_btn.clicked.connect(self.toggle_theme)
        ctrl_lay.addWidget(self.theme_btn)
        lay.addLayout(ctrl_lay)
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

    def do_search(self):
        query = self.search_inp.text().strip()
        if not query:
            return
        lat = self.map_wgt.clat + 0.01
        lon = self.map_wgt.clon + 0.01
        self.map_wgt.set_marker(lat, lon)

    def toggle_theme(self):
        self.map_wgt.toggle_theme()
        if self.map_wgt.is_dark:
            self.theme_btn.setText("Светлая тема")
        else:
            self.theme_btn.setText("Тёмная тема")


def main():
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
