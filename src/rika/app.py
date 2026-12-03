"""Point d'entrée du cœur de Rika : démarrage puis boucle d'attente d'appel."""
import json
import threading
import time
import warnings

from rika import state
from rika.audio.player import player
from rika.compat import hotkeys
from rika.compat.process import clear_console
from rika.config import CALL_HOTKEY, CONVERSATION_PATH, DEBUG_PATH, SERVER_URL, USERNAME, USERNOTE_DIRECTORY
from rika.errors import ExitAgent
from rika.ui.bridge import GUI
from rika.jsonio import Json
from rika.prompts import base_message
from rika.sync import pull_conversation
from rika.voice_call import checkAudioCall, toggleRika


# pydub contient des chaînes non « raw » : Python 3.12 le signale à la première compilation
warnings.filterwarnings( "ignore", message="invalid escape sequence", category=SyntaxWarning )


def _load_conversation() -> list:
    """Charge la conversation (serveur de synchronisation en priorité) et injecte les consignes."""
    conversation = Json.read(CONVERSATION_PATH)
    if SERVER_URL:
        remote = pull_conversation()
        if remote is not None:
            conversation = remote
    while len(conversation) < 2:
        conversation.append(0)
    conversation[0] = {"role": "system", "name": "instructions", "content": base_message}
    with open(USERNOTE_DIRECTORY, "r", encoding="utf-8") as f:
        user_note = f.read()
    conversation[1] = {"role": "user", "name": USERNAME, "content": user_note}
    return conversation


def _save_debug_conversation() -> None:
    """Sauvegarde la conversation à l'arrêt (réelle + copie lisible pour le débogage)."""
    conversation = state.conversation
    if not conversation:
        return
    Json.write(conversation, CONVERSATION_PATH)
    readable = []
    for message in conversation:
        message = dict(message) if isinstance(message, dict) else message
        if isinstance(message, dict) and message.get("role") == "assistant":
            try:
                message["content"] = json.loads(message["content"])
            except (TypeError, json.JSONDecodeError):
                pass  # contenu qui n'est pas du JSON : conservé tel quel
        readable.append(message)
    Json.write(readable, f"{DEBUG_PATH}conversation-debug.json")
    print("\n📝 Debug conversation ( KeyboardInterrupt )\n")
    for i, message in enumerate(readable, start=1):
        if not isinstance(message, dict):
            continue
        print(f"--- Message {i} ---")
        if message.get("name"):
            print(f"Name : {message['name']}")
        content = message.get("content", "")
        if isinstance(content, str):
            print(f"Content : {content}")
        else:
            print(f"Content : {json.dumps(content, ensure_ascii=False, indent=2)}")


def main() -> None:
    """Démarre Rika (équivalent de l'ancien `python Rika.py`)."""
    # imports tardifs : l'interface doit exister avant le chargement lourd des outils
    print("Starting GUI...")
    GUI.startGUI()
    print("Starting Rika...")
    GUI.setInit(True)
    clear_console()

    from rika import bootstrap
    from rika.chat import chat

    bootstrap.init_runtime()
    time.sleep(0.5)

    try:
        hotkeys.add_hotkey(CALL_HOTKEY, toggleRika)
        state.check_audio_call = threading.Thread(target=checkAudioCall, name="Check voice call", daemon=True)
        state.check_audio_call.start()
        while True:
            if state.called:
                try:
                    GUI.displayRika(True)
                    with state.conversation_mutex:
                        state.conversation = _load_conversation()
                    chat()
                except ExitAgent:
                    GUI.displayRika(False)
                    print("Zzz...")
            time.sleep(2)
    except KeyboardInterrupt:
        GUI.quitGUI()
        _save_debug_conversation()
    finally:
        player.close()
