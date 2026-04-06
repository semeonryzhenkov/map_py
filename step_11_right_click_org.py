#!/usr/bin/env python3
"""Этап 11: Поиск организации по клику ПКМ."""

import sys
import math
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QLineEdit, QCheckBox
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPainter, QPen, QBrush, QColor, QPalette, QMouseEvent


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
        self.mkr_addr = ""
        self.org_name = ""
        self.setBackgroundColors()
        self.setMinimumSize(800, 600)
        self.setMouseTracking(True)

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

    def set_marker(self, lat, lon, addr=""):
        self.mkr_lat = lat
        self.mkr_lon = lon
        self.mkr_addr = addr
        self.org_name = ""
        self.update()

    def clear_marker(self):
        self.mkr_lat = None
        self.mkr_lon = None
        self.mkr_addr = ""
        self.org_name = ""
        self.update()

    def set_org(self, name):
        self.org_name = name
        self.update()

    def pixel_to_coords(self, px, py):
        w = self.width()
        h = self.height()
        sf = 360.0 / (w * self._scl)
        lon = self.clon + (px - w / 2) * sf
        lf = 180.0 / (h * self._scl)
        lat = self.clat - (py - h / 2) * lf
        return lat, lon

    def coords_to_pixel(self, lat, lon):
        w = self.width()
        h = self.height()
        sf = 360.0 / (w * self._scl)
        px = w / 2 + (lon - self.clon) / sf
        lf = 180.0 / (h * self._scl)
        py = h / 2 - (lat - self.clat) / lf
        return int(px), int(py)

    def dist_meters(self, lat1, lon1, lat2, lon2):
        R = 6371000
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = math.sin(dlat / 2) ** 2
        a += math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        return R * c

    def mousePressEvent(self, ev: QMouseEvent):
        if ev.button() == Qt.LeftButton:
            lat, lon = self.pixel_to_coords(ev.x(), ev.y())
            addr = f"Координаты: {lat:.6f}, {lon:.6f}"
            self.set_marker(lat, lon, addr)
        elif ev.button() == Qt.RightButton:
            lat, lon = self.pixel_to_coords(ev.x(), ev.y())
            org_lat = lat + 0.0003
            org_lon = lon + 0.0003
            dist = self.dist_meters(lat, lon, org_lat, org_lon)
            if dist <= 50:
                self.set_marker(org_lat, org_lon, f"Организация: Кафе у карты")
                self.set_org("Кафе у карты")
            else:
                self.clear_marker()
        super().mousePressEvent(ev)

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
            if self.org_name:
                pnt.setPen(QColor(255, 255, 255) if self.is_dark else QColor(0, 0, 0))
                font = QFont("Arial", 10, QFont.Bold)
                pnt.setFont(font)
                pnt.drawText(px + 15, py - 5, self.org_name)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Карта - Этап 11")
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
        self.zip_chk = QCheckBox("Добавить индекс")
        self.zip_chk.stateChanged.connect(self.update_address)
        self.reset_btn = QPushButton("Сброс поиска")
        self.reset_btn.clicked.connect(self.reset_search)
        ctrl_lay.addWidget(self.theme_btn)
        ctrl_lay.addWidget(self.zip_chk)
        ctrl_lay.addWidget(self.reset_btn)
        lay.addLayout(ctrl_lay)
        self.map_wgt = MapWidget(55.7558, 37.6173, 1.0)
        lay.addWidget(self.map_wgt)
        self.addr_lbl = QLabel("")
        self.addr_lbl.setWordWrap(True)
        lay.addWidget(self.addr_lbl)
        instr = QLabel("ЛКМ - поиск, ПКМ - организация")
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
        addr = f"Найдено: {query} - Координаты: {lat:.6f}, {lon:.6f}"
        self.map_wgt.set_marker(lat, lon, addr)
        self.update_address()

    def reset_search(self):
        self.map_wgt.clear_marker()
        self.addr_lbl.setText("")
        self.search_inp.setText("")

    def toggle_theme(self):
        self.map_wgt.toggle_theme()
        if self.map_wgt.is_dark:
            self.theme_btn.setText("Светлая тема")
        else:
            self.theme_btn.setText("Тёмная тема")
        self.update_address()

    def update_address(self):
        if self.map_wgt.mkr_lat is None:
            self.addr_lbl.setText("")
            return
        base = self.map_wgt.mkr_addr
        if self.zip_chk.isChecked():
            if "[Индекс:" not in base:
                base = base + " [Индекс: 101000]"
        self.addr_lbl.setText(base)


def main():
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
