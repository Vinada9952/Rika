"""État partagé modifiable à l'exécution.

Le script d'origine partageait ces variables avec des `global` ; une fois le code réparti
en modules, elles vivent ici et sont lues/écrites via `state.<nom>`.
"""
import threading

from rika import config
from rika.threads import Substitute

# audio activé (désactivé pendant un appel clavier, réactivé à la mise en veille)
AUDIO = config.AUDIO

# appel de l'assistant (voix ou raccourci clavier)
called = False
fast_called = False
prompt = ""

# conversation en cours (liste de messages) ; None tant qu'aucun appel n'a eu lieu
conversation = None
conversation_mutex = threading.Lock()

# connectivité et Spotify, renseignés au démarrage (voir rika.bootstrap)
WIFI = False
IS_THERE_SPOTIFY = False
spotify = None

# threads / objets de travail
treating_response = Substitute()
get_all_apps_thread = Substitute()
check_audio_call = None
