import threading
import time
from rika.config import DEBUG_PATH
from rika.jsonio import Json


log_mutex = threading.Lock()

MAX_LOG_ENTRIES = 500

logs = []

def log( message, info, level ):
    item = {
        "level": level,
        "message": message,
        "info": info,
        "moment": time.time()
    }
    with log_mutex:
        logs.append( item )
        # journal borné : sinon il grossit sans fin et chaque appel le réécrit en entier
        del logs[:-MAX_LOG_ENTRIES]
        tmp = logs.copy()
    tmp = sorted(tmp, key=lambda x: x['moment'])
    try:
        Json.write( tmp, f"{DEBUG_PATH}log.json" )
    except OSError as e:
        print( f"Impossible d'écrire le journal : {e}" )

