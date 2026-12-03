import datetime
from rika.compat.process import spawn_detached
from rika import state
from rika.audio.sound import Sound
from rika.config import VOICE


def april_fools_rickroll():
    today = datetime.datetime.now()
    
    if today.day == 1 and today.month == 4:
        try:
            spawn_detached( ["curl", "ASCII.live/rick"], show_output=True )
            if state.AUDIO:
                Sound.generateVoice( "Activation du protocol April Fools", VOICE )
                Sound.playVoice()
        except Exception as e:
            print("Erreur lors de l'exécution de curl :", e)

