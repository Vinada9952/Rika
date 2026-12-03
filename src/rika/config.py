"""Réglages de Rika, lus depuis settings.json (voir rika.paths pour son emplacement)."""
import os
import sys

from rika import paths
from rika.jsonio import Json
from rika.paths import resolve_str


# =====================
# CONFIG
# =====================

def load_settings() -> dict:
    """Lit settings.json ; message clair si Rika n'a pas encore été configuré."""
    path = paths.settings_path()
    try:
        return Json.read( str( path ) )
    except FileNotFoundError:
        sys.exit( f"Fichier de réglages introuvable ({path}). Lancez d'abord : rika setup" )


settings = load_settings()

OMNIROUTE_API_KEY = settings["api"]["api-key"]

# call settings
call_names = settings["call"]["names"]

call_names = sorted( call_names, key=len, reverse=True )

# print( call_names )
CALL_HOTKEY = settings["call"]["hotkey"]

# models settings
MAX_RETRIES = settings["api"]["max-api-retries"]

ASSISTANT_NAME = settings["assistant-name"]

# Audio settings
AUDIO = settings["audio"]["audio"]

VOICE = settings["audio"]["voice"]

AUDIO_DURATION_LIMIT = settings["audio"]["audio-duration-threshold"]

CONFIRMATION_SOUND = resolve_str( settings["audio"]["confirmation-sound"] )

LISTEN_TIME_LIMIT = settings["audio"]["listen-time-limit"]

VOICE_VOLUME = settings["audio"]["voice-volume"]

# Vision settings
SCREENSHOT_DIR = resolve_str( settings["directories"]["cache"]["screenshots"] )

WEBCAM_PATH = resolve_str( settings["directories"]["cache"]["webcam"] )

# code file creation settings
file_extensions = {
    "python": "py",
    "c++": "cpp",
    "java": "java",
    "html": "html",
    "javascript": "js",
    "batch": "bat",
    "css": "css"
}

# Music recognition settings
SAMPLE_RATE = 44100

DURATION = 8

TIMEOUT = 12

SPEAKER_SILENCE_THRESH = 0.005

MIC_SILENCE_THRESH = 0.0005 # beaucoup plus sensible que le speaker

MIC_GAIN = 5.0 # multiplie le volume du micro (augmente si encore trop faible)

# Email settings
SMTP_SERVER = settings["email"]["smtp"]["server"]

SMTP_PORT = settings["email"]["smtp"]["port"]

EMAIL = settings["email"]["agent-email"]["email"]

EMAIL_PASSWORD = settings["email"]["agent-email"]["pwd"]

IMAP_SERVERS = {
    "gmail.com":      ("imap.gmail.com", 993),
    "googlemail.com": ("imap.gmail.com", 993),
    "outlook.com":    ("imap-mail.outlook.com", 993),
    "hotmail.com":    ("imap-mail.outlook.com", 993),
    "live.com":       ("imap-mail.outlook.com", 993),
    "msn.com":        ("imap-mail.outlook.com", 993),
    "yahoo.com":      ("imap.mail.yahoo.com", 993),
    "yahoo.fr":       ("imap.mail.yahoo.com", 993),
    "icloud.com":     ("imap.mail.me.com", 993),
    "me.com":         ("imap.mail.me.com", 993),
}

# directories settings
SEARCH_DIRS = []

for element in settings["directories"]["apps-path"]["get-env"]:
    SEARCH_DIRS.append(
        os.environ.get(
            element["key"],
            element["default"]
        )
    )

for element in settings["directories"]["apps-path"]["expand-user"]:
    SEARCH_DIRS.append(
        os.path.expanduser( element )
    )

for element in settings["directories"]["apps-path"]["normal"]:
    SEARCH_DIRS.append( os.path.expanduser( element ) )

CACHE_PATH = resolve_str( settings["directories"]["cache"]["cache"] )

DEBUG_PATH = resolve_str( settings["directories"]["debug"] )

# User info settings
USERNAME = settings["email"]["user-email"]["name"]

USER_EMAIL = settings["email"]["user-email"]["email"]

PASSWORD = settings["email"]["user-email"]["pwd"]

CONTACT_LIST = Json.read( resolve_str( settings["directories"]["assets"]["contacts"] ) )

USERNOTE_DIRECTORY = resolve_str( settings["directories"]["assets"]["usernote"] )

names = []

for contact in CONTACT_LIST:
    name = contact["name"]
    relation = contact["relation"]
    language = contact["language"]
    names.append( f"    -> {name} ({relation}) - Langue parlé : {language}" )

CONTACT_NAMES = '\n'.join( names )

# Spotify settings
SPOTIFY_CLIENT_ID = settings["spotify-player"]["client-id"]

SPOTIFY_CLIENT_SECRET = settings["spotify-player"]["client-secret"]

DEFAULT_VOLUME = settings["spotify-player"]["default-spotify-volume"]

formatted_devices = ""

DEVICES = settings["spotify-player"]["available-devices"]

DEFAULT_DEVICE = settings["spotify-player"]["default-device"]

for device in DEVICES:
    formatted_devices += f"\n    -> {device}"

PLAYLISTS = Json.read( resolve_str( settings["directories"]["assets"]["playlists"] ) )

playlists_formatted = ''

for playlist in PLAYLISTS:
    playlists_formatted += f"\n    -> {playlist["name"]} ({playlist["type"]}): {playlist["description"]}"

NOTIFICATIONS = settings["gui"]["notifications"]

# Interface graphique : port local, lancement automatique, activation
GUI_PORT = settings["gui"]["communication-port"]
GUI_AUTOSTART = settings["gui"].get( "autostart", True )
GUI_ENABLED = settings["gui"].get( "enabled", True )

THEME_COLOR = settings["gui"]["color"]

# server settings
SERVER_URL = settings["server"]["url"]

SET_CONVERSATION = settings["server"]["set-conversation"]

GET_CONVERSATION = settings["server"]["get-conversation"]

# jeton optionnel pour le serveur de synchronisation (voir rika.server)
SERVER_TOKEN = settings["server"].get( "token" )
SERVER_TIMEOUT = 10  # secondes : évite de bloquer Rika si le serveur ne répond pas

# Custom protocols settings
PROTOCOLS = [ { "name": settings["reset-protocol-name"], "command": "/delete-memory", "description": "" } ] + Json.read( resolve_str( settings["directories"]["assets"]["protocols"] ) )

protocol_list = ''

for protocol in PROTOCOLS:
    if protocol["description"]:
        protocol_list += f"\n    -> {protocol["name"]} ({protocol["command"]}): {protocol["description"]}"
    else:
        protocol_list += f"\n    -> {protocol["name"]}"

CONVERSATION_PATH = resolve_str( settings["directories"]["assets"]["conversation"] )

