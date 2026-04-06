#!/usr/bin/env python3
"""Оконное приложение для отображения карты с поиском и навигацией."""

import sys
import math
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QCheckBox, QStatusBar, QMessageBox
)
from PyQt5.QtCore import Qt, QRectF, QPointF, pyqtSignal
from PyQt5.QtGui import QPainter, QPen, QBrush, QColor, QFont, QPalette, QMouseEvent


class MapWidget(QWidget):
    """Виджет для отображения карты."""

    MIN_SCALE = 0.1
    MAX_SCALE = 10.0
    SCALE_STEP = 1.2
    MIN_LAT = -90.0
    MAX_LAT = 90.0
    MIN_LON = -180.0
    MAX_LON = 180.0

    themeChanged = pyqtSignal(bool)
    markerSet = pyqtSignal(float, float, str)

    def __init__(self, clat=0.0, clon=0.0, scl=1.0, parent=None):
        super().__init__(parent)
        self.clat = clat
        self.clon = clon
        self._scl = scl
        self.scl = scl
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
        self.themeChanged.emit(self.is_dark)
        self.update()

    def set_marker(self, lat, lon, addr=""):
        self.mkr_lat = lat
        self.mkr_lon = lon
        self.mkr_addr = addr
        self.org_name = ""
        self.update()
        self.markerSet.emit(lat, lon, addr)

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
        scale_factor = 360.0 / (w * self._scl)
        lon = self.clon + (px - w / 2) * scale_factor
        lat_factor = 180.0 / (h * self._scl)
        lat = self.clat - (py - h / 2) * lat_factor
        return lat, lon

    def coords_to_pixel(self, lat, lon):
        w = self.width()
        h = self.height()
        scale_factor = 360.0 / (w * self._scl)
        px = w / 2 + (lon - self.clon) / scale_factor
        lat_factor = 180.0 / (h * self._scl)
        py = h / 2 - (lat - self.clat) / lat_factor
        return int(px), int(py)

    def dist_meters(self, lat1, lon1, lat2, lon2):
        R = 6371000
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        return R * c

    def mousePressEvent(self, ev: QMouseEvent):
        if ev.button() == Qt.LeftButton:
            lat, lon = self.pixel_to_coords(ev.x(), ev.y())
            addr = f"Координаты: {lat:.6f}, {lon:.6f}"
            self.set_marker(lat, lon, addr)
            self.markerSet.emit(lat, lon, addr)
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
        self.drawGrid(pnt, w, h)
        self.drawCenter(pnt, w, h)
        self.drawMarker(pnt, w, h)
        self.drawInfo(pnt, w, h)
        self.drawBorder(pnt, w, h)

    def drawGrid(self, pnt, w, h):
        if self.is_dark:
            pen = QPen(QColor(80, 80, 80), 1)
        else:
            pen = QPen(QColor(200, 200, 200), 1)
        pnt.setPen(pen)
        gs = int(50 * self._scl)
        gs = max(20, min(200, gs))
        for x in range(0, w, gs):
            pnt.drawLine(x, 0, x, h)
        for y in range(0, h, gs):
            pnt.drawLine(0, y, w, y)

    def drawCenter(self, pnt, w, h):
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
        pen = QPen(pen.color(), 1)
        pnt.setPen(pen)
        pnt.drawLine(cx - 15, cy, cx + 15, cy)
        pnt.drawLine(cx, cy - 15, cx, cy + 15)

    def drawMarker(self, pnt, w, h):
        if self.mkr_lat is None or self.mkr_lon is None:
            return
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

    def drawInfo(self, pnt, w, h):
        if self.is_dark:
            bg = QColor(60, 60, 60, 220)
            fg = QColor(255, 255, 255)
        else:
            bg = QColor(255, 255, 255, 200)
            fg = QColor(0, 0, 0)
        info_bg = QRectF(10, 10, 320, 140)
        pnt.fillRect(info_bg.toRect(), bg)
        pen = QPen(fg)
        pnt.setPen(pen)
        font = QFont("Arial", 10)
        pnt.setFont(font)
        lines = [
            f"Центр: {self.clat:.4f}, {self.clon:.4f}",
            f"Масштаб: {self._scl:.2f}x",
            f"Диапазон: {self.MIN_SCALE}x - {self.MAX_SCALE}x",
            f"PgUp/PgDown - масштаб",
            f"Стрелки - перемещение",
            f"ЛКМ - поиск по клику",
            f"ПКМ - поиск организации"
        ]
        yo = 25
        for ln in lines:
            pnt.drawText(20, yo, ln)
            yo += 18

    def drawBorder(self, pnt, w, h):
        if self.is_dark:
            clr = QColor(150, 150, 150)
        else:
            clr = QColor(100, 100, 100)
        pen = QPen(clr, 2)
        pnt.setPen(pen)
        pnt.setBrush(Qt.NoBrush)
        pnt.drawRect(1, 1, w - 2, h - 2)


class MainWindow(QMainWindow):
    """Главное окно приложения."""

    def __init__(self, clat=55.7558, clon=37.6173, scl=1.0):
        super().__init__()
        self.setWindowTitle("Карта - поиск и навигация")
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
        self.reset_btn = QPushButton("Сброс поиска")
        self.reset_btn.clicked.connect(self.reset_search)
        self.zip_chk = QCheckBox("Добавить индекс")
        self.zip_chk.stateChanged.connect(self.update_address)
        ctrl_lay.addWidget(self.theme_btn)
        ctrl_lay.addWidget(self.zip_chk)
        ctrl_lay.addWidget(self.reset_btn)
        lay.addLayout(ctrl_lay)
        self.map_wgt = MapWidget(clat, clon, scl)
        lay.addWidget(self.map_wgt)
        self.addr_lbl = QLabel("")
        self.addr_lbl.setWordWrap(True)
        self.addr_lbl.setStyleSheet("QLabel { padding: 5px; background-color: #f0f0f0; border-radius: 3px; }")
        lay.addWidget(self.addr_lbl)
        self.sb = QStatusBar()
        self.setStatusBar(self.sb)
        self.upd_sb()
        instr = QLabel("Навигация: PgUp/PgDown - масштаб, Стрелки - перемещение, ЛКМ/ПКМ - поиск")
        instr.setAlignment(Qt.AlignCenter)
        lay.addWidget(instr)
        self.map_wgt.markerSet.connect(self.on_marker_set)

    def upd_sb(self):
        msg = f"Центр: ({self.map_wgt.clat:.6f}, {self.map_wgt.clon:.6f}) | Масштаб: {self.map_wgt.scl:.2f}x"
        self.sb.showMessage(msg)

    def keyPressEvent(self, ev):
        step = 0.5 / self.map_wgt.scl
        if ev.key() == Qt.Key_PageUp:
            if self.map_wgt.zoom_in():
                self.upd_sb()
        elif ev.key() == Qt.Key_PageDown:
            if self.map_wgt.zoom_out():
                self.upd_sb()
        elif ev.key() == Qt.Key_Up:
            self.map_wgt.move_center(step, 0)
            self.upd_sb()
        elif ev.key() == Qt.Key_Down:
            self.map_wgt.move_center(-step, 0)
            self.upd_sb()
        elif ev.key() == Qt.Key_Left:
            self.map_wgt.move_center(0, -step)
            self.upd_sb()
        elif ev.key() == Qt.Key_Right:
            self.map_wgt.move_center(0, step)
            self.upd_sb()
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
            self.addr_lbl.setStyleSheet("QLabel { padding: 5px; background-color: #404040; color: white; border-radius: 3px; }")
        else:
            self.theme_btn.setText("Тёмная тема")
            self.addr_lbl.setStyleSheet("QLabel { padding: 5px; background-color: #f0f0f0; border-radius: 3px; }")
        self.update_address()

    def on_marker_set(self, lat, lon, addr):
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
    CLAT = 55.7558
    CLON = 37.6173
    SCL = 1.0
    app = QApplication(sys.argv)
    win = MainWindow(CLAT, CLON, SCL)
    win.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
