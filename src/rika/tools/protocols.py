import json
import time
from rika import paths, state
from rika.audio.sound import Sound
from rika.compat.process import run_protocol_command
from rika.config import CONVERSATION_PATH
from rika.config import PROTOCOLS
from rika.config import VOICE
from rika.config import settings
from rika.ui.bridge import GUI
from rika.jsonio import Json
from rika.logs import log
from rika.notifications import sendNotification
from rika.state import conversation_mutex
from rika.sync import push_conversation


def doProtocol( name ):
    for i in range( len( PROTOCOLS ) ):
        if name == PROTOCOLS[i]["name"]:
            if PROTOCOLS[i]["command"] == "/delete-memory":
                with conversation_mutex:
                    state.conversation = [ state.conversation[0], state.conversation[1] ]
                    push_conversation( state.conversation )
                    Json.write( state.conversation, CONVERSATION_PATH )
                sendNotification( "Historique effacé pour alléger la conversation" )
            else:
                # la commande vient de protocols.json, écrit par l'utilisateur
                try:
                    run_protocol_command( PROTOCOLS[i]["command"] )
                except (OSError, ValueError) as e:
                    log( "Protocol execution failed", str( e ), "error" )
                    return f"protocol {name} execution failed", True
            break
    return f"protocol {name} execution success", False

def autoEraseConversation():
    file_name = "conversation" + str(time.time()) + ".json"
    text = f"Votre historique est trop gros, nous allons l'effacer. Si vous voulez conserver certains éléments, le tout sera enregistré dans {file_name} dans votre dossier Téléchargements"
    print( text )
    GUI.setTextToDisplay( text )
    backup = paths.ensure_dir( paths.downloads_dir() ) / file_name
    with open( backup, 'w', encoding="utf-8" ) as f:
        with conversation_mutex:
            json.dump( state.conversation, f, indent=4, ensure_ascii=False )
    if state.AUDIO:
        Sound.waitForSoundTofinish()
        Sound.generateVoice( text, VOICE )
        Sound.playVoice()
    doProtocol( settings["reset-protocol-name"] )
