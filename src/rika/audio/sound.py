import edge_tts
import os
import requests
import speech_recognition as sr
import tempfile
import threading
import time
from rika.audio.player import player
from rika.config import VOICE_VOLUME
from rika.config import CACHE_PATH
from rika.config import LISTEN_TIME_LIMIT
from rika.config import MAX_RETRIES
from rika.config import OMNIROUTE_API_KEY
from rika.logs import log
from rika.model import Model


sound_mutex = threading.Lock()

class Sound:
    def listenSRWhisper() -> str | int:
        def _recognize_fast(audio_data):
            r = sr.Recognizer()
            try:
                return r.recognize_google(audio_data, language="fr-FR")
            except:
                return ""

        def _recognize_whisper(audio_data, result_container):
            tmp_path = None

            try:
                wav_bytes = audio_data.get_wav_data()

                with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                    tmp.write(wav_bytes)
                    tmp_path = tmp.name

                for _ in range(MAX_RETRIES):
                    try:
                        with open(tmp_path, "rb") as f:
                            response = requests.post(
                                "http://localhost:20128/v1/audio/transcriptions",
                                headers={
                                    "Authorization": f"Bearer {OMNIROUTE_API_KEY}",
                                },
                                files={
                                    "file": ("audio.wav", f, "audio/wav")
                                },
                                data={
                                    "model": "auto",
                                    "language": "fr",
                                    "response_format": "text",
                                    "prompt": "Transcription de commandes vocales générales, langage naturel."
                                },
                                timeout=60
                            )

                        response.raise_for_status()

                        result_container["text"] = response.text.strip()
                        return

                    except Exception:
                        pass

                result_container["text"] = ""

            except Exception:
                result_container["text"] = ""

            finally:
                if tmp_path and os.path.exists(tmp_path):
                    os.unlink(tmp_path)

        def _fuse_with_llm(sr_text, whisper_text):
            # Cas critiques
            if not sr_text and not whisper_text:
                return -1
            if not sr_text:
                return whisper_text
            if not whisper_text:
                return sr_text

            # Skip si identique
            if sr_text == whisper_text:
                return sr_text

            config = """
Tu corriges une transcription vocale.

IMPORTANT :
- SR est souvent faux sur mots rares/tecnhiques
- Whisper hallucine souvent

Ta priorité ABSOLUE :
→ garder les mots rares de Whisper
→ garder la structure de SR

Règles STRICTES :
- N'invente RIEN
- Si un mot est différent entre les deux, choisis celui qui semble le plus adapté au contexte.
- Si aucun des 2 mots est adapté au contexte, choisis en un adapté au contexte (ex. Netherite et Minecraft)
- Si 2 mots peuvent être valide dans un même contexte, privilégie whisper
- Corrige les erreurs évidentes
- Phrase courte et naturelle
- Aucune explication

Exemples :
- SR: quelle est la meilleure couche dans Minecraft pour trouver de la NASA right
- WHISPER: Quelle est la meilleure couche en Minecraft pour trouver de la netherite ?
- result : Quelle est la meilleur couche dans Minecraft pour trouver le la netherite ?
        """

            prompt = f"""
SR:
{sr_text}

Whisper:
{whisper_text}

Phrase finale:
        """

            try:
                # response = Model.askGroqModel( SIMPLE_MODEL, [{"role": "system", "content": config}, {"role": "user", "content": prompt}], "low", MAX_RETRIES, Model.Verification.rawResponse )
                # response = Model.askModel(
                #     SIMPLE_MODEL,
                #     [
                #         {
                #             "role": "system",
                #             "content": config
                #         },
                #         {
                #             "role": "user",
                #             "content": prompt
                #         }
                #     ],
                #     verification=Model.Verification.rawResponse
                # )
                response = Model.askModel(
                    [
                        {
                            "role": "system",
                            "content": config
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    Model.Verification.rawResponse
                )
                return response
            except:
                return sr_text or whisper_text or -2

        r = sr.Recognizer()

        with sr.Microphone() as source:
            try:
                r.adjust_for_ambient_noise(source, duration=0.5)
            except:
                pass

            audio_data = r.listen(source, phrase_time_limit=6)

        # =========================
        # 1. SR EN PREMIER
        # =========================
        sr_text = _recognize_fast(audio_data)
        print( f"{sr_text=}" )

        if not sr_text:
            return -1

        # =========================
        # 2. WHISPER (SEULEMENT SI SR OK)
        # =========================
        whisper_result = {"text": ""}

        whisper_thread = threading.Thread(
            target=_recognize_whisper,
            args=(audio_data, whisper_result)
        )
        whisper_thread.start()

        # ⏱️ attendre un peu Whisper
        start_wait = time.time()
        while whisper_thread.is_alive():
            if time.time() - start_wait > 0.6:
                break
            time.sleep(0.01)

        whisper_text = whisper_result["text"]
        # if not whisper_text:
        #     return -1
        print( f"{whisper_text=}" )

        # =========================
        # 3. FUSION
        # =========================
        if not whisper_text:
            return sr_text

        return _fuse_with_llm(sr_text, whisper_text)

    def listen( language: str = "fr-FR" ):
        r = sr.Recognizer()
        with sr.Microphone() as source:
            try:
                r.adjust_for_ambient_noise( 1 )
            except AssertionError:
                pass
            # r.adjust_for_ambient_noise( 1 )
            audio_data = r.listen( source=source, phrase_time_limit=LISTEN_TIME_LIMIT )
        try:
            text = r.recognize_google( audio_data, language=language )
            text = str( text )
            return text
        except sr.UnknownValueError:
            return -1
    
    def getVoices():
        return edge_tts.list_voices()


    def _generateVoice( text, voice ):
        is_correctly_generated = False
        while not is_correctly_generated:
            text = "   " + text.replace( '*', '' ).replace( '\n', ".     " )
            if type( voice ) == str:
                communicate = edge_tts.Communicate( text, voice )
                with sound_mutex:
                    communicate.save_sync( f"{CACHE_PATH}output.mp3" )
            else:
                communicate = edge_tts.Communicate( text, voice["ShortName"] )
                with sound_mutex:
                    communicate.save( f"{CACHE_PATH}output.mp3" )
            
            # Vérifier que le fichier a été créé et n'est pas vide
            if not os.path.exists( f"{CACHE_PATH}output.mp3" ) or os.path.getsize( f"{CACHE_PATH}output.mp3" ) == 0:
                pass
            else:
                is_correctly_generated = True
    
    def generateVoice( text, voice ):
        return Sound._generateVoice( text, voice )
    
    def _playVoice():
        try:
            with sound_mutex:
                player.play( f"{CACHE_PATH}output.mp3", VOICE_VOLUME )
        except OSError as e:
            log(
                "Failed to load MP3 file",
                {
                    "error": str( e ),
                    "file": f"{CACHE_PATH}output.mp3",
                    "file_exists": os.path.exists( f"{CACHE_PATH}output.mp3" ),
                    "file_size": os.path.getsize( f"{CACHE_PATH}output.mp3" ) if os.path.exists( f"{CACHE_PATH}output.mp3" ) else 0
                },
                "warning"
            )
            print( f"Erreur: Impossible de charger le fichier MP3: {e}" )
    
    def _playFile( file_path, reverse: bool = False ):
        try:
            file_to_play = file_path
            
            if reverse:
                from pydub import AudioSegment
                import tempfile
                
                # Charger le fichier MP3
                audio = AudioSegment.from_mp3( file_path )
                # Inverser l'audio
                audio_reversed = audio.reverse()
                
                # Sauvegarder temporairement le fichier inversé
                with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
                    file_to_play = tmp.name
                audio_reversed.export( file_to_play, format="mp3" )
            
            player.play( file_to_play, VOICE_VOLUME )
        except OSError as e:
            log(
                "Failed to load audio file",
                {
                    "error": str( e ),
                    "file": file_path,
                    "file_exists": os.path.exists( file_path ),
                    "file_size": os.path.getsize( file_path ) if os.path.exists( file_path ) else 0
                },
                "warning"
            )
            print( f"Erreur: Impossible de charger le fichier audio {file_path}: {e}" )
    
    def playVoice():
        return Sound._playVoice()
    
    def playFile( file_path, reverse: bool = False ):
        return Sound._playFile( file_path, reverse )
    
    def waitForSoundTofinish():
        player.wait_until_idle()



def init_mixer() -> bool:
    """Démarre le lecteur audio Qt ; False s'il est indisponible."""
    if not player.start():
        log( "Audio output unavailable", "le processus de lecture n'a pas démarré", "error" )
        return False
    return True
