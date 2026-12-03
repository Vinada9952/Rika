"""Les quatre diagrammes : barres, camembert, courbe, boîtes à moustaches.

Chaque diagramme calcule sa taille (`width`, `height`), se dessine (`paint`) et
s'anime (`step`, appelé toutes les 16 ms, renvoie True quand l'animation est finie).
"""
import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPen

from rika.ui.charts import model
from rika.ui.charts.painting import draw_rotated_text, draw_text, line, make_font, pen, text_width
from rika.ui.theme import generate_shades, hex_color

TITLE_BAR_H = 24
WHITE = "#FFFFFF"


class _Base:
    def __init__(self, title: str, theme):
        self.title = title
        self.theme = tuple(theme)
        self.tc = hex_color(self.theme)
        self.title_font = make_font(14, bold=True)
        self.label_font = make_font(10)
        self.width = 0
        self.height = 0

    def step(self) -> bool:
        return True

    def paint(self, painter) -> None:
        raise NotImplementedError


class BandChart(_Base):
    """Barres verticales qui montent jusqu'à leur valeur."""

    def __init__(self, title, data, x_title, y_title, theme):
        super().__init__(title, theme)
        self.labels, self.values = list(map(str, data.keys())), list(data.values())
        self.x_title, self.y_title = x_title, y_title
        max_label_w = max(text_width(self.label_font, k) for k in self.labels)
        title_w = text_width(self.title_font, title)
        self.y_max = model.band_scale(max(self.values))
        grad_w = max(text_width(self.label_font, f"{i * self.y_max / 5:.2f}") for i in range(6))
        self.ml, self.mr = int(grad_w) + 30, 20
        self.mt, self.mb = 60 + TITLE_BAR_H, max(50, int(max_label_w) + 20)
        self.slot = max(60, min(120, int(max_label_w) + 20))
        chart_w = max(self.slot * len(self.values), int(title_w) + 40)
        self.width, self.height = self.ml + chart_w + self.mr, 420
        self.chart_h = self.height - self.mt - self.mb
        self.heights = [0.0] * len(self.values)

    def step(self) -> bool:
        done = True
        for i, value in enumerate(self.values):
            target = value / self.y_max * self.chart_h
            self.heights[i], finished = model.ease_toward(self.heights[i], target, 0.08, 0.5)
            done = done and finished
        return done

    def paint(self, p) -> None:
        w, h = self.width, self.height
        line(p, self.ml, self.mt, self.ml, h - self.mb, WHITE, 2)
        line(p, self.ml, h - self.mb, w - self.mr, h - self.mb, WHITE, 2)
        draw_text(p, w / 2, TITLE_BAR_H + (self.mt - TITLE_BAR_H) / 2, self.title, self.title_font, WHITE)
        draw_text(p, w / 2, h - self.mb / 3, self.x_title, self.label_font, WHITE)
        draw_rotated_text(p, self.ml / 3, h / 2, self.y_title, self.label_font, WHITE)
        step = self.y_max / 5
        for i in range(6):
            y = self.mt + self.chart_h - (i * step / self.y_max) * self.chart_h
            line(p, self.ml - 5, y, self.ml, y, WHITE)
            draw_text(p, self.ml - 10, y, f"{i * step:.2f}", self.label_font, WHITE, "e")
        bar_w = self.slot * 0.6
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(QColor(self.tc)))
        for i, label in enumerate(self.labels):
            xc = self.ml + self.slot * (i + 0.5)
            p.setPen(Qt.NoPen)
            p.setBrush(QBrush(QColor(self.tc)))
            p.drawRect(QRectF(xc - bar_w / 2, h - self.mb - self.heights[i], bar_w, self.heights[i]))
            draw_text(p, xc, h - self.mb + 15, label, self.label_font, WHITE, "n")


class PieChart(_Base):
    """Camembert : les parts s'ouvrent depuis le bas, dans le sens horaire."""

    LINE_OUT, TEXT_PAD, SIZE = 30, 6, 340

    def __init__(self, title, data, theme):
        super().__init__(title, theme)
        self.label_font, self.pct_font = make_font(9), make_font(9, bold=True)
        self.labels, self.values = list(map(str, data.keys())), list(data.values())
        max_label_w = max(text_width(self.label_font, k) for k in self.labels)
        margin = max(self.LINE_OUT + int(max_label_w) + self.TEXT_PAD + 10, 90)
        self.width = max(self.SIZE + margin * 2, int(text_width(self.title_font, title)) + 40)
        self.height = self.SIZE + margin * 2 + TITLE_BAR_H + 40
        self.cx, self.cy = self.width / 2, TITLE_BAR_H + 40 + margin + self.SIZE / 2
        self.r = self.SIZE / 2
        total = sum(self.values)
        self.targets = model.pie_angles(self.values)
        self.shades = generate_shades(self.theme, len(self.values))
        self.pcts = [v / total * 100.0 for v in self.values]
        self.extents = [0.0] * len(self.values)

    def step(self) -> bool:
        done = True
        for i, target in enumerate(self.targets):
            self.extents[i], finished = model.ease_toward(self.extents[i], target, 0.08, 0.08)
            done = done and finished
        return done

    def paint(self, p) -> None:
        draw_text(p, self.width / 2, TITLE_BAR_H + 20, self.title, self.title_font, WHITE)
        rect = QRectF(self.cx - self.r, self.cy - self.r, 2 * self.r, 2 * self.r)
        start = -90.0
        for i, extent in enumerate(self.extents):
            p.setPen(pen("#000000", 1))
            p.setBrush(QBrush(QColor(self.shades[i])))
            # même convention que Tk : 0° = est, sens anti-horaire positif
            p.drawPie(rect, int(start * 16), int(-extent * 16))
            mid = math.radians(start - extent / 2.0)
            cos_v, sin_v = math.cos(mid), math.sin(mid)
            draw_text(p, self.cx + self.r * 0.72 * cos_v, self.cy - self.r * 0.72 * sin_v,
                      f"{self.pcts[i]:.1f}%", self.pct_font, "#000000")
            line(p, self.cx + self.r * cos_v, self.cy - self.r * sin_v,
                 self.cx + (self.r + 12) * cos_v, self.cy - (self.r + 12) * sin_v, "#888888")
            anchor = "w" if cos_v > 0.15 else "e" if cos_v < -0.15 else "center"
            draw_text(p, self.cx + (self.r + self.LINE_OUT) * cos_v, self.cy - (self.r + self.LINE_OUT) * sin_v,
                      self.labels[i], self.label_font, WHITE, anchor)
            start -= extent


class LineChart(_Base):
    """Courbe dont les points montent depuis le bas du graphique."""

    def __init__(self, title, data, x_title, y_title, theme):
        super().__init__(title, theme)
        self.labels, self.values = list(map(str, data.keys())), list(data.values())
        self.x_title, self.y_title = x_title, y_title
        max_label_w = max(text_width(self.label_font, k) for k in self.labels)
        title_w = text_width(self.title_font, title)
        self.y_min, self.y_max = model.line_scale(self.values)
        grad_w = max(text_width(self.label_font, f"{self.y_min + i * (self.y_max - self.y_min) / 5:.2f}") for i in range(6))
        self.ml, self.mr = int(grad_w) + 30, max(int(max_label_w) // 2 + 10, 20)
        self.mt, self.mb = 60 + TITLE_BAR_H, max(50, int(max_label_w) + 20)
        self.slot = max(60, min(120, int(max_label_w) + 20))
        chart_w = max(self.slot * len(self.values), int(title_w) + 40)
        self.width, self.height = self.ml + chart_w + self.mr, 420
        self.chart_h = self.height - self.mt - self.mb
        self.y_range = self.y_max - self.y_min
        self.targets = [self._to_px(v) for v in self.values]
        self.base = self._to_px(self.y_min)
        self.ys = [float(self.base)] * len(self.values)

    def _to_px(self, value: float) -> float:
        return self.height - self.mb - (value - self.y_min) / self.y_range * self.chart_h

    def _x(self, i: int) -> float:
        return self.ml + self.slot * (i + 0.5)

    def step(self) -> bool:
        done = True
        for i, target in enumerate(self.targets):
            self.ys[i], finished = model.ease_toward(self.ys[i], target, 0.08, 0.3)
            done = done and finished
        return done

    def paint(self, p) -> None:
        w, h = self.width, self.height
        line(p, self.ml, self.mt, self.ml, h - self.mb, WHITE, 2)
        line(p, self.ml, h - self.mb, w - self.mr, h - self.mb, WHITE, 2)
        draw_text(p, w / 2, TITLE_BAR_H + (self.mt - TITLE_BAR_H) / 2, self.title, self.title_font, WHITE)
        draw_text(p, w / 2, h - self.mb / 3, self.x_title, self.label_font, WHITE)
        draw_rotated_text(p, self.ml / 3, h / 2, self.y_title, self.label_font, WHITE)
        step = self.y_range / 5
        for i in range(6):
            y_val = self.y_min + i * step
            y_px = self._to_px(y_val)
            line(p, self.ml - 5, y_px, self.ml, y_px, WHITE)
            draw_text(p, self.ml - 10, y_px, f"{y_val:.2f}", self.label_font, WHITE, "e")
            if i > 0:
                line(p, self.ml, y_px, w - self.mr, y_px, "#333333", 1, dashed=True)
        for i, label in enumerate(self.labels):
            draw_text(p, self._x(i), h - self.mb + 15, label, self.label_font, WHITE, "n")
        p.setPen(pen(self.tc, 2, round_cap=True))
        for i in range(len(self.values) - 1):
            p.drawLine(QPointF(self._x(i), self.ys[i]), QPointF(self._x(i + 1), self.ys[i + 1]))
        for i, value in enumerate(self.values):
            p.setPen(pen("#000000", 1))
            p.setBrush(QBrush(QColor(self.tc)))
            p.drawEllipse(QPointF(self._x(i), self.ys[i]), 4, 4)
            draw_text(p, self._x(i), self.ys[i] - 14, f"{value:.2f}", self.label_font, WHITE, "s")


class BoxChart(_Base):
    """Boîtes à moustaches horizontales qui s'étirent depuis la médiane."""

    SLOT = 60

    def __init__(self, title, data, x_title, y_title, theme):
        super().__init__(title, theme)
        self.small_font = make_font(8)
        self.x_title, self.y_title = x_title, y_title
        self.stats = {str(k): model.box_stats(v) for k, v in data.items()}
        all_values = [v for values in data.values() for v in values]
        self.x_min, self.x_max = model.box_scale(all_values)
        self.x_range = self.x_max - self.x_min
        max_label_w = max(text_width(self.label_font, k) for k in self.stats)
        grad_w = max(text_width(self.label_font, f"{self.x_min + i * self.x_range / 5:.2f}") for i in range(6))
        sample_w = text_width(self.small_font, f"{max(all_values):.2f}")
        self.ml, self.mr = int(max_label_w) + 20, int(sample_w) + 16
        self.mt, self.mb = 50 + TITLE_BAR_H, 55
        self.height = self.mt + self.SLOT * len(self.stats) + self.mb
        self.width = max(600, int(text_width(self.title_font, title)) + 80, self.ml + int(grad_w) * 6 + self.mr)
        self.chart_w = self.width - self.ml - self.mr
        self.boxes = []
        for i, (label, (w_low, q1, med, q3, w_high, outliers)) in enumerate(self.stats.items()):
            med_x = self._x(med)
            self.boxes.append({
                "label": label, "cy": self.mt + self.SLOT * (i + 0.5), "stats": (w_low, q1, med, q3, w_high),
                "targets": {"wlow": self._x(w_low), "q1": self._x(q1), "q3": self._x(q3), "whigh": self._x(w_high)},
                "cur": {"wlow": med_x, "q1": med_x, "q3": med_x, "whigh": med_x},
                "med_x": med_x, "outliers": [self._x(o) for o in outliers],
            })

    def _x(self, value: float) -> float:
        return self.ml + (value - self.x_min) / self.x_range * self.chart_w

    def step(self) -> bool:
        done = True
        for box in self.boxes:
            for key, target in box["targets"].items():
                box["cur"][key], finished = model.ease_toward(box["cur"][key], target, 0.08, 0.3)
                done = done and finished
        return done

    def paint(self, p) -> None:
        w, h = self.width, self.height
        tc, tc_dark, tc_med = self.tc, hex_color(self.theme, 0.4), hex_color(self.theme, 0.12)
        line(p, self.ml, h - self.mb, w - self.mr, h - self.mb, WHITE, 2)
        line(p, self.ml, self.mt, self.ml, h - self.mb, WHITE, 2)
        draw_text(p, w / 2, TITLE_BAR_H + (self.mt - TITLE_BAR_H) / 2, self.title, self.title_font, WHITE)
        draw_text(p, w / 2, h - 12, self.x_title, self.label_font, WHITE)
        draw_rotated_text(p, 12, h / 2, self.y_title, self.label_font, WHITE)
        for i in range(6):
            xv = self.x_min + i * self.x_range / 5
            xp = self._x(xv)
            line(p, xp, h - self.mb, xp, h - self.mb + 5, WHITE)
            draw_text(p, xp, h - self.mb + 14, f"{xv:.2f}", self.small_font, WHITE, "n")
            if i > 0:
                line(p, xp, self.mt, xp, h - self.mb, "#333333", 1, dashed=True)
        box_h, whisker_h = self.SLOT * 0.40, self.SLOT * 0.18
        for i, box in enumerate(self.boxes):
            cy, cur = box["cy"], box["cur"]
            w_low, q1, med, q3, w_high = box["stats"]
            draw_text(p, self.ml - 10, cy, box["label"], self.label_font, WHITE, "e")
            if i > 0:
                line(p, self.ml, cy - self.SLOT / 2, w - self.mr, cy - self.SLOT / 2, "#222222")
            p.setPen(pen(tc, 2))
            p.setBrush(QBrush(QColor(tc_med)))
            p.drawRect(QRectF(cur["q1"], cy - box_h / 2, cur["q3"] - cur["q1"], box_h))
            line(p, box["med_x"], cy - box_h / 2, box["med_x"], cy + box_h / 2, tc, 2)
            p.setPen(pen(tc_dark, 1))
            p.setBrush(QBrush())
            for a, b in ((cur["wlow"], cur["q1"]), (cur["q3"], cur["whigh"])):
                pw = pen(tc_dark, 1)
                pw.setDashPattern([4, 3])
                p.setPen(pw)
                p.drawLine(QPointF(a, cy), QPointF(b, cy))
            for key in ("wlow", "whigh"):
                line(p, cur[key], cy - whisker_h / 2, cur[key], cy + whisker_h / 2, tc, 2)
            ly = cy - box_h / 2 - 5
            draw_text(p, cur["wlow"], ly, f"{w_low:.2f}", self.small_font, "#AAAAAA", "s")
            draw_text(p, cur["q1"], ly, f"{q1:.2f}", self.small_font, tc, "s")
            draw_text(p, box["med_x"], ly, f"{med:.2f}", self.small_font, tc, "s")
            draw_text(p, cur["q3"], ly, f"{q3:.2f}", self.small_font, tc, "s")
            draw_text(p, cur["whigh"], ly, f"{w_high:.2f}", self.small_font, "#AAAAAA", "s")
            p.setPen(pen(tc, 1))
            p.setBrush(QBrush())
            for ox in box["outliers"]:
                p.drawEllipse(QPointF(ox, cy), 3, 3)


def build_chart(kind: str, title: str, data: dict, x_title: str, y_title: str, theme):
    """Fabrique le diagramme demandé (`kind` : bandChart, pieChart, lineChart, boxChart)."""
    if kind == "bandChart":
        return BandChart(title, data, x_title, y_title, theme)
    if kind == "pieChart":
        return PieChart(title, data, theme)
    if kind == "lineChart":
        return LineChart(title, data, x_title, y_title, theme)
    if kind == "boxChart":
        return BoxChart(title, data, x_title, y_title, theme)
    raise ValueError(f"diagramme inconnu : {kind}")
