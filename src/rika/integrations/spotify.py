import sys
import os
from spotipy.oauth2 import SpotifyOAuth
import spotipy
from rika.compat.process import spawn_detached
import time
from rika.jsonio import Json


def spotify_commands() -> list:
    """Commandes possibles pour lancer Spotify selon la plateforme (essayées dans l'ordre)."""
    if sys.platform.startswith( "win" ):
        appdata = os.environ.get( "APPDATA", os.path.expanduser( "~/AppData/Roaming" ) )
        return [[os.path.join( appdata, "Spotify", "Spotify.exe" )]]
    if sys.platform == "darwin":
        return [["open", "-a", "Spotify"]]
    return [["spotify"], ["flatpak", "run", "com.spotify.Client"], ["snap", "run", "spotify"]]


class SpotifyPlayer:
    SCOPE = (
        "user-read-playback-state "
        "user-modify-playback-state "
        "user-read-currently-playing"
    )

    def __init__(self, client_id: str, client_secret: str, redirect_uri: str = "https://127.0.0.1:9952/callback"):
        self.sp = spotipy.Spotify(
            auth_manager=SpotifyOAuth(
                client_id=client_id,
                client_secret=client_secret,
                redirect_uri=redirect_uri,
                scope=self.SCOPE,
            )
        )

    def openSpotify(self):
        """Lance Spotify sur l'ordinateur."""
        for argv in spotify_commands():
            try:
                spawn_detached( argv )
                break
            except OSError:
                continue
        time.sleep( 5 )
        

    # ------------------------------------------------------------------ #
    #  Vérification des appareils                                          #
    # ------------------------------------------------------------------ #

    def _get_active_device(self) -> str | None:
        """Retourne l'ID du premier appareil actif, ou None si aucun."""
        devices = self.sp.devices().get("devices", [])
        for d in devices:
            if d["is_active"]:
                return d["id"]
        return None

    def _ensure_device(self) -> str | None:
        """
        Vérifie qu'un appareil Spotify est disponible.
        Si aucun n'est trouvé, appelle openSpotify() et réessaie.
        Retourne l'ID de l'appareil, ou None si toujours indisponible.
        """
        devices = self.sp.devices().get("devices", [])

        if not devices:
            # print("⚠️  Aucun appareil Spotify détecté. Lancement de Spotify...")
            self.openSpotify()

            # Réessaie jusqu'à 5 fois avec 1 seconde d'intervalle
            for attempt in range(5):
                time.sleep(1)
                devices = self.sp.devices().get("devices", [])
                if devices:
                    # print("✅  Spotify détecté !")
                    break
            else:
                # print("❌  Spotify n'a pas pu être lancé.")
                return None

        # Retourne l'appareil actif, sinon le premier disponible
        for d in devices:
            if d["is_active"]:
                return d["id"]
        return devices[0]["id"]

    # ------------------------------------------------------------------ #
    #  Lecture / Pause / Stop                                              #
    # ------------------------------------------------------------------ #
    def setVolume(self, volume: int, device):
        """Définit le volume (0-100)."""
        
        # Limiter le volume entre 0 et 100
        volume = max(0, min(100, volume))
        self.sp.volume(volume, device)
        # print(f"🔊  Volume : {volume}%")

    def play(self, uri: str | None = None, device_id: str | None = None):
        if device_id is None:
            device_id = self._ensure_device()
            if device_id is None:
                return  # Abandon si Spotify n'est pas disponible

        kwargs = {"device_id": device_id}
        if uri:
            if uri.startswith("spotify:track:"):
                kwargs["uris"] = [uri]
            else:
                kwargs["context_uri"] = uri
        self.sp.start_playback(**kwargs)
        # print(f"▶  Lecture lancée{' : ' + uri if uri else ''}")

    def pause(self):
        self.sp.pause_playback()
        # print("⏸  Pause")

    def resume(self):
        self.sp.start_playback()
        # print("▶  Reprise")

    def nextTrack(self):
        self.sp.next_track()
        # print("⏭  Titre suivant")

    def previousTrack(self):
        self.sp.previous_track()
        # print("⏮  Titre précédent")

    def shuffle(self, state: bool = True):
        self.sp.shuffle(state)
        # print(f"🔀  Shuffle : {'activé' if state else 'désactivé'}")

    def nowPlaying(self) -> dict | None:
        time.sleep( 0.5 )
        current = self.sp.current_playback()
        if not current or not current.get("item"):
            return None
        track = current["item"]
        Json.write( track, "a.json" )
        if current["is_playing"]:
            info = {
                "name": track["name"],
                "artists": ", ".join(a["name"] for a in track["artists"]),
                "album": track["album"]["name"],
                "publication": ""
            }
            return info
        return None

    def listDevices(self) -> list[dict]:
        devices = self.sp.devices().get("devices", [])
        return devices

    def search(self, query: str, search_type: str = "track", limit: int = 5) -> list[dict]:
        results = self.sp.search(q=query, type=search_type, limit=limit)
        
        types = search_type.split(",")
        items = []
        
        for t in types:
            key = f"{t.strip()}s"  # "track" -> "tracks", "playlist" -> "playlists"
            if key in results:
                for item in results[key]["items"]:
                    if item is not None:  # ← filtre les None
                        item["_search_type"] = t.strip()  # on tag chaque item avec son type
                        items.append(item)
        
        return items, search_type

    class SearchTypes:
        def mix( *types ):
            return ','.join( types )

        TRACK = "track"
        ALBUM = "album"
        ARTIST = "artist"
        PLAYLIST = "playlist"

        def isInTypes( types ):
            if type( types ) == str:
                if types.find( ',' ) != -1:
                    types = types.split( ',' )
                else:
                    if types not in ["track", "album", "artist", "playlist"]:
                        return False
            if type( types ) == list:
                for item in types:
                    if item not in ["track", "album", "artist", "playlist"]:
                        return False
            return True

