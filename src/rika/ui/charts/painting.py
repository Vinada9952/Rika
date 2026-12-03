"""Outils de dessin QPainter communs aux diagrammes."""
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QFontMetricsF, QPen

FAMILIES = ["Helvetica", "Arial", "DejaVu Sans", "Sans Serif"]


def make_font(size: int, bold: bool = False) -> QFont:
    font = QFont()
    font.setFamilies(FAMILIES)
    font.setPointSize(size)
    font.setBold(bold)
    return font


def text_width(font: QFont, text: str) -> float:
    return QFontMetricsF(font).horizontalAdvance(str(text))


def draw_text(painter, x: float, y: float, text, font: QFont, color: str, anchor: str = "center") -> None:
    """Texte ancré comme le Canvas Tk : 'center', 'e', 'w', 'n', 's'."""
    metrics = QFontMetricsF(font)
    width, height = metrics.horizontalAdvance(str(text)), metrics.height()
    left, top = x - width / 2, y - height / 2
    if anchor == "e":
        left, top = x - width, y - height / 2
    elif anchor == "w":
        left, top = x, y - height / 2
    elif anchor == "n":
        left, top = x - width / 2, y
    elif anchor == "s":
        left, top = x - width / 2, y - height
    painter.setFont(font)
    painter.setPen(QColor(color))
    painter.drawText(QRectF(left, top, width + 2, height), Qt.AlignLeft | Qt.AlignVCenter, str(text))


def draw_rotated_text(painter, x: float, y: float, text, font: QFont, color: str) -> None:
    """Texte centré en (x, y), tourné de 90° vers le haut (titre de l'axe Y)."""
    painter.save()
    painter.translate(x, y)
    painter.rotate(-90)
    draw_text(painter, 0, 0, text, font, color)
    painter.restore()


def pen(color: str, width: float = 1.0, dashed: bool = False, round_cap: bool = False) -> QPen:
    result = QPen(QColor(color), width)
    if dashed:
        result.setDashPattern([4, 6])
    if round_cap:
        result.setCapStyle(Qt.RoundCap)
    return result


def line(painter, x0, y0, x1, y1, color: str, width: float = 1.0, dashed: bool = False) -> None:
    painter.setPen(pen(color, width, dashed))
    painter.drawLine(QPointF(x0, y0), QPointF(x1, y1))
