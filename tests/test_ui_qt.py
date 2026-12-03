"""Tests Qt hors écran (QT_QPA_PLATFORM=offscreen, voir conftest)."""
import pytest

pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)

from PySide6.QtGui import QFont, QFontMetricsF, QGuiApplication  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from rika.ui.charts.charts import build_chart  # noqa: E402
from rika.ui.charts.window import ChartWindow  # noqa: E402

THEME = [3, 232, 252]
CASES = {
    "bandChart": {"Lundi": 3.2, "Mardi": 5, "Mercredi": 2.5},
    "pieChart": {"A": 40, "B": 25, "C": 35},
    "lineChart": {"Jan": -2, "Fév": 3.5, "Mar": 8},
    "boxChart": {"G1": [1, 2, 3, 4, 5, 30], "G2": [3, 4, 4, 5]},
}


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


@pytest.mark.parametrize("kind", CASES)
def test_chart_animates_then_renders_pixels(app, kind):
    chart = build_chart(kind, "Titre", CASES[kind], "X", "Y", THEME)
    window = ChartWindow("Titre", chart)
    window.show()
    for _ in range(2000):
        if chart.step():
            break
    else:
        pytest.fail("l'animation ne se termine pas")
    image = window.grab().toImage()
    assert (image.width(), image.height()) == (int(chart.width), int(chart.height))
    assert image.hasAlphaChannel()
    # le contenu dessiné n'est pas vide
    assert any(image.pixelColor(x, y).alpha() > 0 for x in range(0, image.width(), 7) for y in range(0, image.height(), 7))
    window.close()


def test_copy_puts_transparent_image_in_clipboard(app):
    chart = build_chart("bandChart", "T", CASES["bandChart"], "X", "Y", THEME)
    window = ChartWindow("T", chart)
    window.show()
    window.copy_to_clipboard()
    assert not QGuiApplication.clipboard().pixmap().isNull()
    window.close()


def test_unknown_chart_kind_is_rejected(app):
    with pytest.raises(ValueError):
        build_chart("donutChart", "T", {"a": 1}, "", "", THEME)


def test_wrap_text(app):
    from rika.ui.overlay.window import wrap_text

    metrics = QFontMetricsF(QFont("Sans Serif", 12))
    width = metrics.horizontalAdvance("bonjour tout le monde")
    assert wrap_text("bonjour tout le monde", metrics, width + 5) == ["bonjour tout le monde"]
    lines = wrap_text("bonjour tout le monde", metrics, metrics.horizontalAdvance("bonjour") + 2)
    assert lines[0] == "bonjour" and " ".join(lines) == "bonjour tout le monde"
    assert wrap_text("a\n\nb", metrics, 500) == ["a", "", "b"]
    assert wrap_text(-1, metrics, 100) == [""]
