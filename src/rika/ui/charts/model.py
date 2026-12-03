"""Calculs des diagrammes (échelles, statistiques, animation) : aucun import Qt, donc testable seul."""
import math
import statistics
from numbers import Real

MAX_POINTS = 500  # limite de sécurité : le modèle de langage fournit les données


def _is_number(value) -> bool:
    return isinstance(value, Real) and not isinstance(value, bool) and math.isfinite(value)


def validate_chart_data(kind: str, data) -> None:
    """Lève ValueError si les données ne conviennent pas au diagramme demandé."""
    if not isinstance(data, dict) or not data:
        raise ValueError("les données doivent être un dictionnaire non vide")
    if len(data) > MAX_POINTS:
        raise ValueError(f"trop de valeurs (maximum {MAX_POINTS})")
    if kind == "boxChart":
        for label, values in data.items():
            if not isinstance(values, list) or not values or not all(_is_number(v) for v in values):
                raise ValueError(f"« {label} » doit contenir une liste de nombres")
            if len(values) > MAX_POINTS:
                raise ValueError(f"trop de valeurs pour « {label} »")
        return
    if not all(_is_number(v) for v in data.values()):
        raise ValueError("toutes les valeurs doivent être des nombres")
    if kind == "pieChart":
        if any(v < 0 for v in data.values()) or sum(data.values()) <= 0:
            raise ValueError("un camembert exige des valeurs positives de somme non nulle")
    elif kind == "bandChart":
        if max(data.values()) <= 0:
            raise ValueError("un diagramme en barres exige au moins une valeur positive")


def ease_toward(current: float, target: float, ease: float = 0.08, threshold: float = 0.5):
    """Un pas d'animation à décélération exponentielle ; renvoie (valeur, terminé)."""
    diff = target - current
    if abs(diff) < threshold:
        return target, True
    return current + diff * ease, False


def band_scale(max_value: float) -> float:
    """Sommet de l'axe Y des barres (arrondi au demi supérieur)."""
    return (int(max_value * 2) + 1) / 2.0


def line_scale(values) -> tuple:
    """(y_min, y_max) de l'axe Y d'une courbe."""
    min_val, max_val = min(values), max(values)
    value_range = max_val - min_val if max_val != min_val else max_val
    raw_top = max_val + value_range * 0.1
    return min(0.0, min_val), (int(raw_top * 2) + 1) / 2.0


def box_stats(values) -> tuple:
    """(moustache basse, Q1, médiane, Q3, moustache haute, valeurs aberrantes)."""
    s = sorted(values)
    n = len(s)
    med = statistics.median(s)
    lower, upper = s[:n // 2], s[n // 2 + (n % 2):]
    q1 = statistics.median(lower) if lower else s[0]
    q3 = statistics.median(upper) if upper else s[-1]
    iqr = q3 - q1
    w_low = max(s[0], q1 - 1.5 * iqr)
    w_high = min(s[-1], q3 + 1.5 * iqr)
    outliers = [v for v in s if v < w_low or v > w_high]
    return w_low, q1, med, q3, w_high, outliers


def box_scale(all_values) -> tuple:
    """(x_min, x_max) de l'axe horizontal des boîtes à moustaches."""
    low, high = min(all_values), max(all_values)
    value_range = high - low if high != low else abs(high)
    x_max = (int((high + value_range * 0.08) * 2) + 1) / 2.0
    x_min = int((low - value_range * 0.08) * 2) / 2.0
    return x_min, x_max


def pie_angles(values) -> list:
    """Angle (degrés) de chaque part, proportionnel à la somme totale."""
    total = sum(values)
    return [v / total * 360.0 for v in values]
