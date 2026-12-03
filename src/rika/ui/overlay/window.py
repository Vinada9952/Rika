"""Fenêtre de l'overlay : calque plein écran transparent, au premier plan, insensible aux clics."""
import time

from PySide6.QtCore import QObject, QPointF, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QCursor, QFont, QFontDatabase, QFontMetricsF, QGuiApplication, QPainter
from PySide6.QtWidgets import QWidget

from rika import paths
from rika.ui.overlay.sprites import Loading, LoadingBar, Rika, SystemOn, SystemReady
from rika.ui.overlay.textinput import TextInput
from rika.ui.overlay.video import load_frames

FRAME_MS = 33          # ~30 images par seconde
IDLE_SECONDS = 10      # sans activité, Rika revient au centre en grand


def wrap_text(text, metrics: QFontMetricsF, max_width: float) -> list:
    """Découpe le texte en lignes selon la largeur maximale en pixels (retours à la ligne respectés)."""
    if text == -1 or text == -2:
        return [""]
    lines = []
    for paragraph in str(text).split("\n"):
        if paragraph == "":
            lines.append("")
            continue
        current = ""
        for word in paragraph.split():
            candidate = current + (" " if current else "") + word
            if metrics.horizontalAdvance(candidate) > max_width:
                if current:
                    lines.append(current)
                current = word
            else:
                current = candidate
        if current:
            lines.append(current)
    return lines


class OverlayApi(QObject):
    """Fonctions appelées par le cœur de Rika (depuis le thread réseau)."""

    quit_requested = Signal()

    def __init__(self, window: "OverlayWindow"):
        super().__init__()
        self._window = window

    def quitGUI(self):
        self.quit_requested.emit()  # signal : traité par le thread Qt

    def setInit(self, state: bool):
        self._window.initiating = state

    def setLoading(self, load):
        self._window.loaded = load

    def displayRika(self, value: bool):
        self._window.display_rika = value
        if not value:
            self._window.text = ""
        self._window.last_movement = 0

    def setTextToDisplay(self, value):
        self._window.text = value

    def textInput(self, value: bool):
        self._window.text_input.set_visible(value)


class OverlayWindow(QWidget):
    def __init__(self, settings: dict):
        super().__init__()
        geometry = QGuiApplication.primaryScreen().geometry()
        self.origin = geometry.topLeft()
        self.W, self.H = geometry.width(), geometry.height()
        self.color = tuple(settings["gui"]["color"])
        self.send = lambda message: None  # remplacé une fois connecté au cœur

        self.setWindowTitle("Rika")
        self.setWindowFlags(
            Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool
            | Qt.WindowTransparentForInput | Qt.WindowDoesNotAcceptFocus
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setGeometry(geometry)

        font_id = QFontDatabase.addApplicationFont(paths.resolve_str(settings["gui"]["font"]))
        families = QFontDatabase.applicationFontFamilies(font_id) if font_id >= 0 else []
        self.font_family = families[0] if families else "Sans Serif"

        blender = "./assets/gui/Blender/"
        self.initiating_sprite = Loading(load_frames(paths.resolve_str(blender + "loading0001-0250.avi")), self.W, self.H)
        self.loading_bar = LoadingBar(self.W / 1.95, (self.W / 4.29, self.H / 26), self.W, self.color)
        self.ready_sprite = SystemReady(load_frames(paths.resolve_str(blender + "ready0001-0250.avi")), self.W, self.H)
        self.system_on_sprite = SystemOn(load_frames(paths.resolve_str(blender + "on0001-0250.avi")), self.W, self.H)
        self.rika = Rika(load_frames(paths.resolve_str(blender + "Rika0001-0250.avi")), self.W, self.H)
        self.text_input = TextInput()

        self.initiating = False
        self.loaded = 0
        self.ready = False
        self.display_rika = False
        self.last_movement = 0
        self.text = ""
        self.system_display = False
        self._last_text = ""
        self._last_state = ""

        self.api = OverlayApi(self)
        self._timer = QTimer(self)
        self._timer.setInterval(FRAME_MS)
        self._timer.timeout.connect(self._tick)
        self._timer.start()

    # ── logique d'une image (reprise de la boucle principale d'origine) ─────
    def _tick(self) -> None:
        W, H = self.W, self.H
        if self.loaded == 100 and not self.ready:
            self.ready = True
            self.ready_sprite.set_to_frame(1)
        if self.text_input.visible:
            self.last_movement = int(time.time())
        if self.text_input.paste_requested:
            self.text_input.paste(QGuiApplication.clipboard().text())

        if int(time.time()) - self.last_movement > IDLE_SECONDS:
            self.system_display = False
            self.rika.set_size(W / 3, W / 3)
            self.rika.set_pos((W / 3, H / 5))
        else:
            self.rika.set_size(W / 7, W / 7)
            cursor = QCursor.pos() - self.origin
            if cursor.x() < W / 7 and cursor.y() >= H / 4 * 3:
                self.rika.set_pos((W - W / 7 - 20, H - W / 7 - 20))
                if not self.system_display:
                    self.system_display = True
                    self.system_on_sprite.set_to_frame(1)
            elif cursor.x() > W / 7 * 4 and cursor.y() >= H / 4 * 3:
                self.rika.set_pos((20, H - W / 7 - 20))

        self.rika.update(FRAME_MS, self.ready, self.display_rika)
        self.loading_bar.update(self.loaded, self.initiating)
        self.initiating_sprite.update(FRAME_MS, self.initiating)
        self.ready_sprite.update(FRAME_MS)
        self.text_input.apply_accents()
        self.system_on_sprite.update(FRAME_MS)

        current_text = self.text_input.get_text()
        current_state = self.text_input.state
        if current_text is not None and current_text != self._last_text:
            self.send({"variable": "text_input_text", "value": current_text})
        if current_state != self._last_state:
            self.send({"variable": "text_input_state", "value": current_state})
        self._last_text, self._last_state = current_text, current_state
        self.update()

    # ── dessin ──────────────────────────────────────────────────────────────
    def _font(self, pixel_size: int) -> QFont:
        font = QFont(self.font_family)
        font.setPixelSize(pixel_size)
        return font

    def paintEvent(self, _event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        p.setRenderHint(QPainter.TextAntialiasing)
        color = QColor(*self.color)
        W = self.W
        if self.ready:
            self._paint_text(p, color)
        self.initiating_sprite.paint(p)
        self.loading_bar.paint(p)
        self.ready_sprite.paint(p)
        self.rika.paint(p)
        self._paint_input(p, color)
        self.system_on_sprite.paint(p)
        p.end()

    def _paint_text(self, p: QPainter, color: QColor) -> None:
        W = self.W
        font_size = max(12, int(25 * self.rika.current_size[0] / (W / 3)))
        max_width = W / 3 if self.rika.current_size[0] / 2560 > 1 / 4 else W / 2 - self.rika.current_size[0]
        font = self._font(font_size)
        metrics = QFontMetricsF(font)
        x = self.rika.x - max_width if self.rika.x + self.rika.w / 2 > W / 2 else self.rika.x + self.rika.w
        y = self.rika.y
        p.setFont(font)
        p.setPen(color)
        for text_line in wrap_text(self.text, metrics, max_width):
            p.drawText(QPointF(x, y + metrics.ascent()), text_line)
            y += metrics.lineSpacing()

    def _paint_input(self, p: QPainter, color: QColor) -> None:
        if self.text_input.state == "hidden":
            return
        font = self._font(28)
        metrics = QFontMetricsF(font)
        cursor = "|" if (int(time.time() * 1000) // 500) % 2 == 0 else ""
        base_x, base_y = self.W // 4, self.H // 4
        top = int(self.H // 2 * 0.75)
        p.setFont(font)
        p.setPen(color)
        for i, text_line in enumerate(wrap_text(self.text_input.input_text + cursor, metrics, self.W / 2)):
            width = metrics.horizontalAdvance(text_line)
            p.drawText(QPointF(base_x + (self.W // 2 - width) // 2, base_y + top + metrics.height() * i + metrics.ascent()), text_line)
