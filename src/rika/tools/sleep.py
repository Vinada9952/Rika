import time
from rika import state
from rika.audio.sound import Sound
from rika.config import CONFIRMATION_SOUND
from rika.config import CONVERSATION_PATH
from rika.errors import ExitAgent
from rika.ui.bridge import GUI
from rika.jsonio import Json
from rika.state import conversation_mutex
from rika.sync import push_conversation


# =====================
# TOOL: sleepSystem
# =====================
def sleepSystem( exception, audio ):
    time.sleep( 1 )
    Sound.waitForSoundTofinish()
    state.fast_called = False
    state.AUDIO = True
    GUI.textInput( False )
    GUI.setTextToDisplay( '' )
    GUI.displayRika( False )
    state.called = False
    # conversation.append(
    #     {
    #         "role": "system",
    #         "content": f"{moment()}"
    #     }
    # )
    with conversation_mutex:
        push_conversation( state.conversation )
        Json.write( state.conversation, CONVERSATION_PATH )
        state.conversation = None
    if audio:
        Sound.playFile( CONFIRMATION_SOUND, True )
    if exception:
        raise ExitAgent()

