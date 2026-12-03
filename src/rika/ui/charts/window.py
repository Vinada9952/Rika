"""Fenêtre flottante d'un diagramme : sans bordure, fond transparent, déplaçable.

Ctrl+C copie une capture PNG transparente dans le presse-papiers (Windows, Linux, macOS) ;
Ctrl+X copie puis ferme.
"""
from PySide6.QtCore import QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QGuiApplication, QPainter
from PySide6.QtWidgets import QWidget

from rika.ui.charts.painting import draw_text, make_font
from rika.ui.charts.charts import TITLE_BAR_H

CLOSE_SIZE = 18
FRAME_MS = 16
START_DELAY_MS = 200


class ChartWindow(QWidget):
    def __init__(self, title: str, chart, x: int = 100, y: int = 100):
        super().__init__()
        self.chart = chart
        self._title = title
        self._hover_close = False
        self.setWindowTitle(title)
        self.setWindowFlags(Qt.Window | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setGeometry(x, y, int(chart.width), int(chart.height))
        self._timer = QTimer(self)
        self._timer.setInterval(FRAME_MS)
        self._timer.timeout.connect(self._tick)
        QTimer.singleShot(START_DELAY_MS, self._timer.start)

    # ── animation ───────────────────────────────────────────────────────────
    def _tick(self) -> None:
        if self.chart.step():
            self._timer.stop()
        self.update()

    # ── dessin ──────────────────────────────────────────────────────────────
    def _close_rect(self) -> QRectF:
        return QRectF(self.width() - CLOSE_SIZE - 4, 3, CLOSE_SIZE, CLOSE_SIZE)

    def paintEvent(self, _event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QColor("#333333"))
        p.setBrush(QColor("#1a1a1a"))
        p.drawRect(0, 0, self.width() - 1, TITLE_BAR_H)
        draw_text(p, self.width() / 2, TITLE_BAR_H / 2, self._title, make_font(9), "#AAAAAA")
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#ff5555" if self._hover_close else "#cc3333"))
        p.drawRect(self._close_rect())
        draw_text(p, self._close_rect().center().x(), self._close_rect().center().y(), "X", make_font(9, bold=True), "#FFFFFF")
        self.chart.paint(p)
        p.end()

    # ── souris / clavier ────────────────────────────────────────────────────
    def mousePressEvent(self, event) -> None:
        if event.button() != Qt.LeftButton:
            return
        pos = event.position()
        if self._close_rect().contains(pos):
            self.close()
        elif pos.y() <= TITLE_BAR_H and self.windowHandle() is not None:
            self.windowHandle().startSystemMove()

    def mouseMoveEvent(self, event) -> None:
        hover = self._close_rect().contains(event.position())
        if hover != self._hover_close:
            self._hover_close = hover
            self.update()

    def keyPressEvent(self, event) -> None:
        if event.modifiers() & Qt.ControlModifier and event.key() in (Qt.Key_C, Qt.Key_X):
            self.copy_to_clipboard()
            if event.key() == Qt.Key_X:
                QTimer.singleShot(50, self.close)
            return
        super().keyPressEvent(event)

    def copy_to_clipboard(self) -> None:
        """Capture du diagramme avec fond transparent (PNG) dans le presse-papiers."""
        QGuiApplication.clipboard().setPixmap(self.grab())
