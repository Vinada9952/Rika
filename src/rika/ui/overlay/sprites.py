"""Animations de l'overlay. La logique reprend celle des sprites d'origine.

Chaque sprite garde une liste d'images (QImage) et une position ; `update` fait avancer
l'animation, `paint` dessine l'image courante. Aucun import Qt n'est nécessaire pour la
logique : les images ne sont manipulées que pour leur taille et pour être dessinées.
"""
from PySide6.QtCore import QRectF
from PySide6.QtGui import QColor

LOOP_FRAME = 230  # image où les animations bouclent / attendent


class Loading:
    """Anneau de chargement : avance pendant l'initialisation, finit sa séquence ensuite."""

    def __init__(self, frames, width: float, height: float):
        self.frames = frames
        self.screen_w, self.screen_h = width, height
        self.frame_number = 0
        self.frame_updated = False
        self.image = frames[0]
        self.last_image = frames[0]
        self.y = 0.0
        self.scale = 1.0  # facteur appliqué à la taille à l'écran

    def set_to_frame(self, number: int) -> None:
        self.frame_number = max(0, min(number, len(self.frames) - 1))

    def _rect(self) -> QRectF:
        w = self.screen_w * self.scale
        h = self.image.height() * self.screen_w / self.image.width() * self.scale
        return QRectF(0, self.y, w, h)

    def update(self, dt: float, initiating: bool) -> None:
        self.frame_updated = False
        if initiating:
            if self.frame_number < LOOP_FRAME:
                self.frame_number = min(self.frame_number + 1, len(self.frames) - 1)
                self.image = self.frames[self.frame_number]
                self.frame_updated = True
        elif self.frame_number != 0:
            if self.frame_number < LOOP_FRAME:
                self.frame_number = LOOP_FRAME
            self.frame_number += 1
            if self.frame_number >= len(self.frames):
                self.frame_number = 0
            self.image = self.frames[self.frame_number]
            self.frame_updated = True
        if not self.frame_updated:
            self.image = self.last_image

    def paint(self, painter) -> None:
        painter.drawImage(self._rect(), self.image)


class SystemReady(Loading):
    """« Système prêt » : joue une fois quand le chargement atteint 100 %."""

    def update(self, dt: float) -> None:  # noqa: D401 - signature propre à ce sprite
        self.frame_updated = False
        if self.frame_number != 0:
            self.frame_number += 1
            if self.frame_number >= len(self.frames):
                self.frame_number = 0
            self.image = self.frames[self.frame_number]
            self.y = self.screen_h / 3
            self.frame_updated = True
        if self.frame_number == 50:
            self.set_to_frame(LOOP_FRAME)
        if not self.frame_updated:
            self.image = self.last_image


class SystemOn(Loading):
    """Pastille « système actif » en bas de l'écran (dixième de la taille de l'image)."""

    def update(self, dt: float) -> None:
        self.frame_updated = False
        if self.frame_number != 0:
            self.frame_number += 1
            if self.frame_number >= len(self.frames):
                self.frame_number = 0
            self.image = self.frames[self.frame_number]
            self.scale = 0.1
            self.y = self.screen_h - self.screen_h / 10
            self.frame_updated = True
        if self.frame_number == 50:
            self.set_to_frame(LOOP_FRAME)
        if not self.frame_updated:
            self.image = self.last_image
            self.scale = 1.0


class Rika:
    """Avatar de Rika : se déplace et change de taille avec une interpolation douce."""

    def __init__(self, frames, width: float, height: float):
        self.frames = frames
        self.frame_number = 0
        self.frame_updated = False
        self.image = frames[0]
        self.last_image = frames[0]
        self.current_pos = (width / 3, height / 5)
        self.current_size = (width / 3, width / 3)
        self.target_pos = (0.0, 0.0)
        self.target_size = (0.0, 0.0)
        self.x, self.y = 0.0, 0.0
        self.w, self.h = width / 3, width / 3

    def set_size(self, width: float, height: float) -> None:
        self.target_size = (width, height)

    def set_pos(self, pos: tuple) -> None:
        self.target_pos = pos

    def set_to_frame(self, number: int) -> None:
        self.frame_number = max(0, min(number, len(self.frames) - 1))

    def _advance(self) -> None:
        self.frame_number += 1
        if self.frame_number >= len(self.frames):
            self.frame_number = 0
        self.image = self.frames[self.frame_number]
        self.x, self.y = self.current_pos
        self.w, self.h = self.current_size
        self.frame_updated = True

    def update(self, dt: float, ready: bool, display: bool) -> None:
        self.frame_updated = False
        if ready:
            cs, ts = self.current_size, self.target_size
            self.current_size = (cs[0] + (ts[0] - cs[0]) / 10, cs[1] + (ts[1] - cs[1]) / 10)
            cp, tp = self.current_pos, self.target_pos
            self.current_pos = (cp[0] + (tp[0] - cp[0]) / 10, cp[1] + (tp[1] - cp[1]) / 10)
            if display:
                self._advance()
                if self.frame_number == LOOP_FRAME:
                    self.set_to_frame(20)
            elif self.frame_number != 0:
                self._advance()
        if not self.frame_updated:
            self.image = self.last_image

    def paint(self, painter) -> None:
        painter.drawImage(QRectF(self.x, self.y, self.w, self.h), self.image)


class LoadingBar:
    """Barre de progression du chargement."""

    def __init__(self, full_size: float, pos: tuple, width: float, color):
        self.full_size = full_size
        self.x, self.y = pos
        self.thickness = width / 90
        self.color = QColor(*color)
        self.current_percent = 0.0

    def update(self, percentage_load: float, initiating: bool) -> None:
        speed = (percentage_load - self.current_percent) / 5
        if not initiating:
            speed = -self.current_percent / 4
        if self.current_percent < 0:
            self.current_percent = 0
        self.current_percent += speed

    def paint(self, painter) -> None:
        painter.fillRect(QRectF(self.x, self.y, max(0.0, self.current_percent * self.full_size / 100), self.thickness), self.color)
