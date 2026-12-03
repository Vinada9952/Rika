from rika import state
from rika.logs import log


def setMusicState( state: bool ):

    if not state.IS_THERE_SPOTIFY:
        log( "Playing spotify error", "No spotify, Impossible de faire jouer de la musique", "error" )
        return "Impossible de faire jouer de la musique", True
    
    while True:
        devices = state.spotify.listDevices()
        # print( f"{devices=}" )
        log( "Spotify devices", devices, "info" )
        if devices == []:
            state.spotify.openSpotify()
        else:
            break


    if state:
        state.spotify.resume()
        return "La chanson a bien été repartie", False
    else:
        state.spotify.pause()
        return "La chanson a bien été pausé", False

def changeMusicTrack( target: str ):

    if not state.IS_THERE_SPOTIFY:
        log( "Playing spotify error", "No spotify, Impossible de faire jouer de la musique", "error" )
        return "Impossible de faire jouer de la musique", True
    
    while True:
        devices = state.spotify.listDevices()
        # print( f"{devices=}" )
        log( "Spotify devices", devices, "info" )
        if devices == []:
            state.spotify.openSpotify()
        else:
            break

    if target == "next":
        state.spotify.nextTrack()
        return "La prochaine musique joue maintenant", False
    elif target == "previous":
        state.spotify.previousTrack()
        return "La musique précédente joue maintenant", False
    else:
        return f"Le choix \"{target}\" n'est pas valide, acceptés : \"next\" ou \"previous\"", True

def playMusic( search, types, choosed_device, volume ):
    devices = state.spotify.listDevices()
    if not state.IS_THERE_SPOTIFY:
        log( "Playing spotify error", "No spotify, Impossible de faire jouer de la musique", "error" )
        return "Impossible de faire jouer de la musique", True
    try:
        while True:
            devices = state.spotify.listDevices()
            # print( f"{devices=}" )
            log( "Spotify devices", devices, "info" )
            if devices == []:
                state.spotify.openSpotify()
            else:
                break
        found = False
        for device in devices:
            if device["type"] == choosed_device:
                found = True
                device_id = device["id"]
        if not found:
            return "Appareil impossible à trouver. Assurez vous que l'application est ouverte sur l'appareil en question", True
        results, _ = state.spotify.search( search, types )
        state.spotify.play( results[0]["uri"], device_id )
        state.spotify.setVolume( volume, device_id )
        return "Succès pour faire jouer le titre", False
    except Exception as e:
        log( "Spotify error", str( e ), "error" )
        return "Erreur pour faire jouer le contenu", True

