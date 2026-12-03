"""Couleurs dérivées de la couleur thème (calcul pur, sans Qt)."""
import colorsys


def hex_color(rgb, factor: float = 1.0) -> str:
    """'#rrggbb' à partir d'un triplet RGB, assombri par `factor` (1.0 = inchangé)."""
    return "#{:02x}{:02x}{:02x}".format(*(max(0, min(255, int(c * factor))) for c in rgb))


def generate_shades(base_rgb, n: int) -> list:
    """Génère n teintes à partir de la couleur thème (luminosité décroissante, teinte légèrement décalée)."""
    r, g, b = [x / 255.0 for x in base_rgb]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    shades = []
    for i in range(n):
        t = i / max(n - 1, 1)
        new_h = (h + t * 0.18) % 1.0
        new_s = max(0.3, s - t * 0.25)
        new_v = 0.95 - t * 0.45
        nr, ng, nb = colorsys.hsv_to_rgb(new_h, new_s, new_v)
        shades.append("#{:02x}{:02x}{:02x}".format(int(nr * 255), int(ng * 255), int(nb * 255)))
    return shades
