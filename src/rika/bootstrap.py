"""Initialisation de Rika au démarrage (ce que le script d'origine faisait à l'import)."""
import os
import threading

from rika import loading, state
from rika.audio.sound import init_mixer
from rika.config import CACHE_PATH, DEBUG_PATH, SCREENSHOT_DIR, SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET
from rika.integrations.spotify import SpotifyPlayer
from rika.logs import log
from rika.network import hasWifiAccess
from rika.tools.apps import getAllAppsThread

TOTAL_STEPS = 6


def _clean_cache() -> None:
    """Vide le cache (fichiers seulement) et crée les dossiers nécessaires."""
    os.makedirs(CACHE_PATH, exist_ok=True)
    os.makedirs(DEBUG_PATH, exist_ok=True)
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)
    for element in os.listdir(CACHE_PATH):
        chemin = os.path.join(CACHE_PATH, element)
        if os.path.isfile(chemin):
            os.remove(chemin)
    for element in os.listdir(SCREENSHOT_DIR):
        chemin = os.path.join(SCREENSHOT_DIR, element)
        if os.path.isfile(chemin):
            os.remove(chemin)


def _init_spotify() -> None:
    if not state.WIFI:
        state.IS_THERE_SPOTIFY = False
        log("No wifi access", "Spotify features will be unavailable", "warning")
        return
    try:
        state.spotify = SpotifyPlayer(SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET)
        state.IS_THERE_SPOTIFY = True
    except Exception as e:  # identifiants absents ou invalides : Spotify reste optionnel
        state.IS_THERE_SPOTIFY = False
        log("Error creating spotify instance", str(e), "warning")


def init_runtime() -> None:
    """Prépare le cache, l'audio, le réseau, Spotify et le scan des applications."""
    loading.start(TOTAL_STEPS)
    init_mixer()
    loading.step()
    _clean_cache()
    loading.step()
    state.WIFI = hasWifiAccess()
    log("Wifi connexion", state.WIFI, "info")
    loading.step()
    _init_spotify()
    loading.step()
    state.get_all_apps_thread = threading.Thread(target=getAllAppsThread, name="scanapps", daemon=True)
    state.get_all_apps_thread.start()
    loading.step()
    loading.step()
