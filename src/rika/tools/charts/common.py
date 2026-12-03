def _generate_shades(base_rgb, n):
    """
    Génère n teintes à partir de la couleur thème.
    On fait varier la luminosité et légèrement la saturation en HSV.
    """
    import colorsys
    r, g, b = [x / 255.0 for x in base_rgb]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    shades = []
    for i in range(n):
        # Répartir les teintes : alterner luminosité + décaler légèrement la teinte
        t        = i / max(n - 1, 1)
        new_h    = (h + t * 0.18) % 1.0        # légère rotation de teinte
        new_s    = max(0.3, s - t * 0.25)       # désaturation progressive
        new_v    = 0.95 - t * 0.45              # de lumineux à sombre
        nr, ng, nb = colorsys.hsv_to_rgb(new_h, new_s, new_v)
        shades.append('#{:02x}{:02x}{:02x}'.format(
            int(nr * 255), int(ng * 255), int(nb * 255)
        ))
    return shades

