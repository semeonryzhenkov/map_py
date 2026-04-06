#!/usr/bin/env python3
"""
Оконное приложение для отображения карты с использованием PyQt5.
Поддерживает:
- Отображение карты по заданным координатам и масштабу
- Изменение масштаба клавишами PgUp (увеличить) и PgDown (уменьшить)
- Отслеживание предельных значений масштаба
"""

import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QLabel, QStatusBar
from PyQt5.QtCore import Qt, QRectF, QPointF
from PyQt5.QtGui import QPainter, QPen, QBrush, QColor, QFont, QPalette


class MapWidget(QWidget):
    """Виджет для отображения карты."""
    
    # Предельные значения масштаба
    MIN_SCALE = 0.1
    MAX_SCALE = 10.0
    SCALE_STEP = 1.2
    
    def __init__(self, center_lat=0.0, center_lon=0.0, scale=1.0, parent=None):
        super().__init__(parent)
        
        # Координаты центра карты (широта, долгота)
        self.center_lat = center_lat
        self.center_lon = center_lon
        
        # Масштаб отображения
        self._scale = scale
        self.scale = scale
        
        # Цвета для отрисовки
        self.setBackgroundColors()
        
        # Минимальный размер виджета
        self.setMinimumSize(800, 600)
        
    def setBackgroundColors(self):
        """Установить цвета фона."""
        self.setAutoFillBackground(True)
        palette = self.palette()
        palette.setColor(QPalette.Window, QColor(240, 248, 255))  # Светло-голубой фон
        self.setPalette(palette)
    
    @property
    def scale(self):
        """Геттер для масштаба."""
        return self._scale
    
    @scale.setter
    def scale(self, value):
        """Сеттер для масштаба с проверкой предельных значений."""
        if value < self.MIN_SCALE:
            value = self.MIN_SCALE
        elif value > self.MAX_SCALE:
            value = self.MAX_SCALE
        self._scale = value
        self.update()  # Перерисовать виджет
    
    def zoom_in(self):
        """Увеличить масштаб (PgUp)."""
        new_scale = self._scale * self.SCALE_STEP
        if new_scale <= self.MAX_SCALE:
            self.scale = new_scale
            return True
        return False
    
    def zoom_out(self):
        """Уменьшить масштаб (PgDown)."""
        new_scale = self._scale / self.SCALE_STEP
        if new_scale >= self.MIN_SCALE:
            self.scale = new_scale
            return True
        return False
    
    def set_center(self, lat, lon):
        """Установить новые координаты центра карты."""
        self.center_lat = lat
        self.center_lon = lon
        self.update()
    
    def paintEvent(self, event):
        """Обработчик события перерисовки."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        width = self.width()
        height = self.height()
        
        # Рисуем сетку координат
        self.drawGrid(painter, width, height)
        
        # Рисуем центр карты
        self.drawCenter(painter, width, height)
        
        # Рисуем информацию о текущем состоянии
        self.drawInfo(painter, width, height)
        
        # Рисуем рамку
        self.drawBorder(painter, width, height)
    
    def drawGrid(self, painter, width, height):
        """Нарисовать сетку координат."""
        pen = QPen(QColor(200, 200, 200), 1)
        painter.setPen(pen)
        
        # Количество линий сетки зависит от масштаба
        grid_spacing = int(50 * self._scale)
        min_spacing = 20
        max_spacing = 200
        grid_spacing = max(min_spacing, min(max_spacing, grid_spacing))
        
        # Вертикальные линии
        for x in range(0, width, grid_spacing):
            painter.drawLine(x, 0, x, height)
        
        # Горизонтальные линии
        for y in range(0, height, grid_spacing):
            painter.drawLine(0, y, width, y)
    
    def drawCenter(self, painter, width, height):
        """Нарисовать маркер центра карты."""
        center_x = width // 2
        center_y = height // 2
        
        # Круг в центре
        pen = QPen(QColor(255, 0, 0), 2)
        painter.setPen(pen)
        painter.setBrush(QBrush(QColor(255, 0, 0, 100)))
        painter.drawEllipse(center_x - 8, center_y - 8, 16, 16)
        
        # Перекрестие
        pen = QPen(QColor(255, 0, 0), 1)
        painter.setPen(pen)
        painter.drawLine(center_x - 15, center_y, center_x + 15, center_y)
        painter.drawLine(center_x, center_y - 15, center_x, center_y + 15)
    
    def drawInfo(self, painter, width, height):
        """Нарисовать информацию о текущем состоянии."""
        # Полупрозрачный фон для текста
        info_bg = QRectF(10, 10, 280, 100)
        painter.fillRect(info_bg.toRect(), QColor(255, 255, 255, 200))
        
        # Текст информации
        pen = QPen(QColor(0, 0, 0))
        painter.setPen(pen)
        font = QFont("Arial", 10)
        painter.setFont(font)
        
        info_text = [
            f"Центр карты:",
            f"  Широта: {self.center_lat:.6f}°",
            f"  Долгота: {self.center_lon:.6f}°",
            f"Масштаб: {self._scale:.2f}x",
            f"Диапазон: {self.MIN_SCALE}x - {self.MAX_SCALE}x",
            f"PgUp/PgDown - изменить масштаб"
        ]
        
        y_offset = 25
        for line in info_text:
            painter.drawText(20, y_offset, line)
            y_offset += 18
    
    def drawBorder(self, painter, width, height):
        """Нарисовать рамку вокруг виджета."""
        pen = QPen(QColor(100, 100, 100), 2)
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        painter.drawRect(1, 1, width - 2, height - 2)


class MainWindow(QMainWindow):
    """Главное окно приложения."""
    
    def __init__(self, center_lat=55.7558, center_lon=37.6173, scale=1.0):
        super().__init__()
        
        self.setWindowTitle("Карта - просмотр координат")
        self.setGeometry(100, 100, 900, 700)
        
        # Создать центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout для центрального виджета
        layout = QVBoxLayout()
        central_widget.setLayout(layout)
        
        # Создать виджет карты
        self.map_widget = MapWidget(center_lat, center_lon, scale)
        layout.addWidget(self.map_widget)
        
        # Создать строку состояния
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.update_status_bar()
        
        # Инструкция
        instruction = QLabel(
            "Навигация: PgUp - увеличить масштаб, PgDown - уменьшить масштаб"
        )
        instruction.setAlignment(Qt.AlignCenter)
        layout.addWidget(instruction)
    
    def update_status_bar(self):
        """Обновить строку состояния."""
        msg = (f"Центр: ({self.map_widget.center_lat:.6f}, {self.map_widget.center_lon:.6f}) | "
               f"Масштаб: {self.map_widget.scale:.2f}x | "
               f"Диапазон: {self.map_widget.MIN_SCALE}x - {self.map_widget.MAX_SCALE}x")
        self.status_bar.showMessage(msg)
    
    def keyPressEvent(self, event):
        """Обработчик нажатий клавиш."""
        if event.key() == Qt.Key_PageUp:
            # Увеличить масштаб
            if self.map_widget.zoom_in():
                self.update_status_bar()
        elif event.key() == Qt.Key_PageDown:
            # Уменьшить масштаб
            if self.map_widget.zoom_out():
                self.update_status_bar()
        else:
            # Передать событие базовому классу
            super().keyPressEvent(event)


def main():
    """Точка входа в приложение."""
    # Параметры по умолчанию (можно изменить программно)
    # Пример: координаты Москвы
    CENTER_LATITUDE = 55.7558
    CENTER_LONGITUDE = 37.6173
    INITIAL_SCALE = 1.0
    
    app = QApplication(sys.argv)
    
    # Создать и показать главное окно
    window = MainWindow(CENTER_LATITUDE, CENTER_LONGITUDE, INITIAL_SCALE)
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
