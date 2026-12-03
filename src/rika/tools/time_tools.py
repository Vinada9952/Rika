import calendar
import datetime
import threading
import time
from rika import state
from rika.audio.sound import Sound
from rika.config import VOICE
from rika.logs import log
from rika.notifications import sendNotification
from rika.state import conversation_mutex


# =====================
# TOOL: getLocalisation
# =====================
# def getLocalisation():
#     try:
#         response = requests.get( "https://ipinfo.io/json" )
#         data = str( response.json() )
#         # print( "localisation saved" )
#         return data, True
#     except Exception as e:
#         return "Erreur pour obtenir la localisation", True


def moment_actuel() -> dict:
    """
    Retourne un dictionnaire avec toutes les informations sur le moment actuel.
    """
    def _moment_journee(heure: int) -> str:
        if 5 <= heure < 12:
            return "matin"
        elif 12 <= heure < 14:
            return "midi"
        elif 14 <= heure < 18:
            return "après-midi"
        elif 18 <= heure < 22:
            return "soirée"
        else:
            return "nuit"
    maintenant = datetime.datetime.now()

    return {
        "date": {
            "annee": maintenant.year,
            "mois": maintenant.month,
            "nom_mois": maintenant.strftime("%B"),
            "jour": maintenant.day,
            "nom_jour": maintenant.strftime("%A"),
            "jour_de_annee": maintenant.timetuple().tm_yday,
            "semaine_de_annee": maintenant.isocalendar()[1],
            "trimestre": (maintenant.month - 1) // 3 + 1,
        },
        "heure": {
            "heure": maintenant.hour,
            "minute": maintenant.minute,
            "seconde": maintenant.second,
            "microseconde": maintenant.microsecond,
            "periode": "AM" if maintenant.hour < 12 else "PM",
            "moment_journee": _moment_journee(maintenant.hour),
        },
        "formats": {
            "iso": maintenant.isoformat(),
            "date_seule": maintenant.strftime("%Y-%m-%d"),
            "heure_seule": maintenant.strftime("%H:%M:%S"),
            "lisible": maintenant.strftime("%A %d %B %Y à %H:%M:%S"),
            "timestamp_unix": maintenant.timestamp(),
        },
        "calendrier": {
            "est_weekend": maintenant.weekday() >= 5,
            "jours_dans_mois": calendar.monthrange(maintenant.year, maintenant.month)[1],
            "est_annee_bissextile": calendar.isleap(maintenant.year),
        },
    }

class StopWatch:
    class ChronoNotStarted( Exception ):
        """Chrono not started"""
        pass

    class ChronoNotStopped( Exception ):
        """Chrono not stopped"""
        pass

    class TimerNotStarted( Exception ):
        """Timer not started"""
        pass

    def timestampToDict(total_seconds: float):
        if total_seconds < 0:
            return {"error": "La durée ne peut pas être négative."}
        
        if total_seconds == 0:
            return {
                "jours": 0, "heures": 0, "minutes": 0, "secondes": 0,
                "milliseconde": 0, "microseconde": 0, "duree_totale_secondes": 0.0
            }

        # 1. Détermination des unités fixes
        
        # Calcul des jours
        SECONDS_POUR_UN_JOUR = 24 * 60 * 60 # 86400
        jours = int(total_seconds // SECONDS_POUR_UN_JOUR)
        
        # Calcul des secondes restantes après déduction des jours
        seconds_restantes = total_seconds % SECONDS_POUR_UN_JOUR
        
        # Calcul des heures
        SECONDS_POUR_UNE_HEURE = 60 * 60 # 3600
        heures = int(seconds_restantes // SECONDS_POUR_UNE_HEURE)
        
        # Calcul des secondes restantes après déduction des heures
        seconds_restantes = seconds_restantes % SECONDS_POUR_UNE_HEURE
        
        # Calcul des minutes
        minutes = int(seconds_restantes // 60)
        
        # Calcul des secondes et du reste de la précision
        secondes = int(seconds_restantes % 60)
        
        # La précision (millisecondes/microsecondes) vient de la partie flottante
        # On utilise la soustraction pour obtenir la partie décimale totale
        duree_entiere_seconde = int(total_seconds)
        partie_flottante = total_seconds - duree_entiere_seconde
        
        microsecondes = int(partie_flottante * 1000000)
        milliseconde = int(round(microsecondes / 1000))
        
        
        resultat = {
            "duree_totale_secondes": round(total_seconds, 4),
            "jours": jours,
            "heures": heures,
            "minutes": minutes,
            "secondes": secondes,
            "milliseconde": milliseconde,
            "microseconde": microsecondes,
        }
        
        return resultat


    class chrono:
        start_time = -1
        stop_time = -1

        def start( self ):
            self.start_time = time.time()
        
        def stop( self ):
            if self.start_time == -1:
                raise StopWatch.ChronoNotStarted( "Chrono not started. Please start the chonometer before stopping it" )
            self.stop_time = time.time() 

        def getMesuredTime( self ):
            if self.start_time == -1:
                raise StopWatch.ChronoNotStarted( "Chrono not started. Please start the chonometer before mesuring its time" )
            if self.stop_time == -1:
                raise StopWatch.ChronoNotStopped( "Chrono not stopped. Please stop the chonometer before mesuring its time" )
            mesured = self.stop_time - self.start_time
            return StopWatch.timestampToDict( mesured )

        def resetChrono( self ):
            self.start_time = -1
            self.stop_time = -1
    
    class timer:
        duration = 0
        target = None
        args = ()
        thread = None
        start_time = -1
        def __init__( self, duration, finish_target, args = () ):
            self.duration = duration
            self.target = finish_target
            self.args = args
            
        def _cooldown( self ):
            time.sleep( self.duration )
            self.start_time = -1
            self.target(*self.args)
        
        def start( self ):
            self.thread = threading.Thread( target=self._cooldown, name="timer" )
            self.start_time = time.time()
            self.thread.start()
        
        def getRemainingTime( self ):
            if self.start_time == -1:
                raise StopWatch.TimerNotStarted( "Timer not started. Please start timer before getting remaining time" )
            difference = time.time() - self.start_time
            duration = StopWatch.timestampToDict( difference )["duree_totale_secondes"]
            if self.duration - duration < 0:
                return 0.0
            return self.duration - duration
        
        def waitTimer( self ):
            self.thread.join()

timer = None

chrono = StopWatch.chrono()

def whenTimerFinished( say, audio ):
    sendNotification( say )
    if audio:
        Sound.waitForSoundTofinish()
        Sound.generateVoice( say, VOICE )
        Sound.playVoice()
    with conversation_mutex:
        state.conversation.append(
            {
                "role": "user",
                "content": "Timer terminé",
                "name": "timerFinished"
            }
        )

def startTimer( say, duration ):
    global timer
    timer = StopWatch.timer( duration, whenTimerFinished, ( say, state.AUDIO ) )
    timer.start()
    return f"Timer de {duration} secondes parti", False

def getRemainingTimerTime():
    try:
        return "Il reste " + str( timer.getRemainingTime() ) + "s au timer", True
    except StopWatch.TimerNotStarted:
        return "Le timer n'a pas été parti ou est terminé", True

def startChrono():
    chrono.resetChrono()
    chrono.start()
    return "Chronomètre parti", False

def getChrono():
    try:
        chrono.stop()
        return str( chrono.getMesuredTime() ) + 's', True
    except StopWatch.ChronoNotStarted:
        return "Le chronomètre n'est pas parti.", True

def getTime():
    try:
        return moment_actuel(), True
    except Exception as e:
        log( "Error while getting time", str( e ), "error" )
        return "Error pour obtenir le temps présent", True

