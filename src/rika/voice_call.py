import json
import time
from rika import state
from rika.audio.sound import Sound
from rika.config import ASSISTANT_NAME
from rika.config import call_names
from rika.logs import log


def toggleRika():
    print( f"{ASSISTANT_NAME} Called" )
    # GUI.forceTopMost()
    state.called = True
    state.AUDIO = False

poncuation = '''!()-[]{};:'"\\,<>./?@#$%^&*_~'''

def checkAudioCall():
    while True:
        # print( f"check if called by audio : {called=}" )
        if not state.called:
            print( "..." )
            # question = Sound.listen()
            question = Sound.listenSRWhisper()

            if type( question ) == str:
                formatted = question.translate( str.maketrans( '', '', poncuation ) )
                calls = formatted.lower().split( ' ' )
                for call_name in call_names:
                    for call in calls:
                        if call.lower() == call_name.lower():
                            log(
                                "call name found",
                                json.dumps(
                                    {
                                        "full": question,
                                        "detected": call_name,
                                        "all": call_names,
                                        "agent": ASSISTANT_NAME
                                    },
                                    indent=4
                                ),
                                "info"
                            )
                            state.prompt = question.lower().replace( call_name.lower(), ASSISTANT_NAME )
                            if len( calls ) > 1:
                                state.fast_called = True
                                print( state.prompt )
                            state.called = True
                            break
                    if state.called:
                        break
            if not state.called:
                print( question )
            if state.called and not state.fast_called:
                print( ASSISTANT_NAME )
        else:
            time.sleep( 1 )

