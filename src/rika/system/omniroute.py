import shutil

from rika.compat.process import spawn_detached


def omnirouteServer():
    """Démarre le routeur de modèles OmniRoute s'il est installé (npm install -g omniroute)."""
    executable = shutil.which( "omniroute" )
    if executable is None:
        print( "omniroute introuvable : installez-le avec `npm install -g omniroute`" )
        return None
    return spawn_detached( [executable], show_output=True )
