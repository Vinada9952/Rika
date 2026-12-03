"""Décodage des vidéos d'animation (fond noir rendu transparent)."""
from PySide6.QtGui import QImage

ALPHA_THRESHOLD = 25  # plus haut = enlève plus de noir


def load_frames(path: str) -> list:
    """Charge toutes les images d'une vidéo en QImage RGBA ; l'alpha vient de la luminosité."""
    import cv2

    capture = cv2.VideoCapture(path)
    if not capture.isOpened():
        raise OSError(f"Impossible d'ouvrir la vidéo : {path}")
    frames = []
    try:
        while True:
            ok, frame = capture.read()
            if not ok:
                break
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            _, alpha = cv2.threshold(gray, ALPHA_THRESHOLD, 255, cv2.THRESH_BINARY)
            rgba = cv2.cvtColor(frame, cv2.COLOR_BGR2RGBA)
            rgba[:, :, 3] = alpha
            height, width = rgba.shape[:2]
            # copy() : le QImage ne doit pas dépendre du tampon numpy temporaire
            frames.append(QImage(rgba.data, width, height, width * 4, QImage.Format_RGBA8888).copy())
    finally:
        capture.release()
    if not frames:
        raise OSError(f"Vidéo vide : {path}")
    return frames
