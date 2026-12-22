print( "importing librairies..." )
from requests.exceptions import ConnectionError, Timeout, RequestException
from urllib.parse import unquote, urlparse, parse_qs
from pygrabber.dshow_graph import FilterGraph
from email.utils import parsedate_to_datetime
from spotipy.oauth2 import SpotifyOAuth
from email.header import decode_header
from email.mime.text import MIMEText
from tkinter import font as tkfont
from PIL import Image, ImageChops
from json import JSONDecodeError
from groq import BadRequestError
from groq import APIStatusError
import speech_recognition as sr
from plyer import notification
from typing import List, Dict
from bs4 import BeautifulSoup
from shazamio import Shazam
import uiautomation as auto
from tkinter import font
import soundfile as sf
import win32clipboard
from groq import Groq
from ddgs import DDGS
import pyaudiowpatch
import tkinter as tk
import numpy as np
import webbrowser
import statistics
import pywintypes
import subprocess
import threading
import traceback
import tempfile
import requests
import edge_tts
import keyboard
import calendar
import datetime
import win32con
import win32api
import win32gui
import colorsys
import asyncio
import win32ui
import smtplib
import logging
import spotipy
import imaplib
import ctypes
import ollama
import base64
import pygame
import random
import socket
import queue
import email
import glob
import json
import math
import time
import cv2
import sys
import mss
import io
import re
import os
import gc

print( "Starting GUI..." )

class Json:
    def write( informations: dict, json_name: str ):
        json_object = json.dumps( informations, indent=4, default=str )
        with open( json_name, 'w', encoding="utf-8" ) as outfile:
            outfile.write( json_object )
    def read( json_name: str ):
        with open( json_name, 'r', encoding="utf-8" ) as infile:
            informations = json.load( infile )
        return informations

serveur_socket = socket.socket( socket.AF_INET, socket.SOCK_STREAM )

serveur_socket.bind( ( '0.0.0.0', Json.read( "./settings.json" )["gui"]["communication-port"] ) )
client_socket = None

socket_running = True
to_send = ""
queue_send = []

gui_mutex = threading.Lock()

def onReceiveSocket():
    global socket_running
    # Réception des données
    while socket_running:
        received = client_socket.recv( 1024 ).decode( 'utf-8' )
        if received.find( '\n' ) != -1:
            informations = received.split( '\n' )
        else:
            informations = [received]
        for i, information in enumerate( informations ):
            if len( information ) == 0:
                informations.pop( i )

        for information in informations:
            data = json.loads( information )
            if data["variable"] == "text_input_text":
                global text_input_text
                text_input_text = data["value"]
            elif data["variable"] == "text_input_state":
                global text_input_state
                text_input_state = data["value"]
            elif data["variable"] == "gui_ready":
                global gui_ready
                gui_ready = data["value"]
            # print( "new data receive in socket :", json.dumps( data, indent=4 ) )
        time.sleep( 0.1 )

def send():
    global to_send, queue_send, socket_running, client_socket, gui_mutex
    while socket_running:
        if queue_send:
            # Envoi d'un message au client
            message = None
            with gui_mutex:
                message = queue_send.pop( 0 )
            message = str( message )
            # message = message.replace( '\n', '' )
            if not message.endswith( "\n" ):
                message += "\n"
            client_socket.sendall( message.encode('utf-8') )
            time.sleep( 0.001 )
        else:
            time.sleep( 0.1 )

def sendDataSocket( value: str ):
    global queue_send, to_send, gui_mutex
    with gui_mutex:
        queue_send.append( value )

def quitSocket():
    global socket_running
    socket_running = False

socket_receive_thread = threading.Thread( target=onReceiveSocket, name="RIKA-RX-GUI" )
socket_send_thread = threading.Thread( target=send, name="RIKA-TX-GUI" )

socket_receive_thread.daemon = True
socket_send_thread.daemon = True

text_input_text = None
text_input_state = "hidden"

# def gui():
#     subprocess.run( ["python3", "./gui.py"] )
#     # os.system( "python3 ./gui.py" )

gui_ready = False

class GUI:
    def startGUI():
        global serveur_socket, client_socket, socket_send_thread, socket_receive_thread
        # thread_gui = threading.Thread( target=gui )
        # thread_gui.start()
        # subprocess.Popen( ["python3", "./gui.py"], creationflags=subprocess.DETACHED_PROCESS, shell=False)
        serveur_socket.listen()
        client_socket, _ = serveur_socket.accept()
        socket_send_thread.start()
        socket_receive_thread.start()
        global gui_ready
        while not gui_ready:
            print( f"{gui_ready=}" )
            time.sleep( 1 )


    def quitGUI():
        global socket_send_thread, socket_receive_thread
        sendDataSocket(
            json.dumps(
                {
                    "function": "quitGUI",
                    "args": None
                }
            )
        )
        quitSocket()


    def setInit( state: bool ):
        time.sleep( 0.1 )
        sendDataSocket(
            json.dumps(
                {
                    "function": "setInit",
                    "args": (state)
                }
            )
        )

    def setLoading( load ):
        if load == 100:
            for i in range( 10 ):
                sendDataSocket(
                    json.dumps(
                        {
                            "function": "setLoading",
                            "args": (int( load ))
                        }
                    )
                )
                time.sleep( 0.1 )
        else:
            sendDataSocket(
                json.dumps(
                    {
                        "function": "setLoading",
                        "args": (int( load ))
                    }
                )
            )

    def displayRika( value ):
        sendDataSocket(
            json.dumps(
                {
                    "function": "displayRika",
                    "args": (value)
                }
            )
        )
    
    def setTextToDisplay( value ):
        sendDataSocket(
            json.dumps(
                {
                    "function": "setTextToDisplay",
                    "args": (value)
                }
            )
        )
    
    def textInput( value: bool ):
        sendDataSocket(
            json.dumps(
                {
                    "function": "textInput",
                    "args": (value)
                }
            )
        )

    def getInput():
        global text_input_text
        tmp = text_input_text
        text_input_text = None
        return tmp
    
    def getTextInputState():
        global text_input_state
        return text_input_state


GUI.startGUI()

print( "Starting Rika..." )

GUI.setInit( True )

os.system( "cls" )

load_print = 0

load_number = -1

def loadPrint():
    global load_number
    global load_print
    # return
    def read( file_name: str ):
        return_file = []
        try:
            file = open( file_name, 'r', encoding="utf-8" )
            brut_file = file.read()+'\n'
            file.close()
            traitement = ''
            for i in range( len( brut_file ) ):
                for j in range( len( brut_file[i] ) ):
                    if brut_file[i][j] == '\n':
                        return_file.append( traitement )
                        traitement = ''
                    else:
                        traitement += brut_file[i][j]
            return return_file
        except FileNotFoundError:
            return FileNotFoundError

    load_print += 1
    # f = '\n'.join( read( "C:/Users/" ) )
    if load_number == -1:
        f = '\n'.join( read( __file__ ) )
        count = f.count( "loadPrint()#c" )-1
        load_number = count
    else:
        count = load_number

    bar = '[' + ( '.'*100 ) + ']'


    for i in range( int( load_print*100/count ) ):
        bar = bar.replace( '.', '#', 1 )

    percentage = load_print*100/count

    GUI.setLoading( percentage )

    print( bar, f"{load_print}/{count}", end='\r' )
    if load_print == count:
        print( "\n" )
        GUI.setInit( False )


loadPrint()#c

class ExitAgent( Exception ):
    def __init__(self, message = "Agent exit"):
        log( "ExitAgent", message, "error" )

loadPrint()#c

class NotValidResponse( Exception ):
    def __init__(self, message):
        log( "NotValidResponse", message, "error" )

loadPrint()#c

class NoResponseError( Exception ):
    def __init__(self, message):
        log( "NoResponseError", message, "error" )

loadPrint()#c

class FunctionEnd( SystemExit ):
    pass

loadPrint()#c

class ThreadWithReturnValue( threading.Thread ):
    
    def __init__(self, group=None, target=None, name=None,
                 args=(), kwargs={}, Verbose=None):
        threading.Thread.__init__(self, group, target, name, args, kwargs)
        self._return = None

    def run(self):
        if self._target is not None:
            self._return = self._target(*self._args,
                                                **self._kwargs)
    def join(self, *args):
        threading.Thread.join(self, *args)
        return self._return

loadPrint()#c

class Substitute:
    def join(self, *args, **kwargs):
        return

loadPrint()#c

pygame.mixer.init()
sound_mutex = threading.Lock()
WHISPER_MODEL_INSTANCE = None
WHISPER_MODEL_DEVICE = None
WHISPER_MODEL_LOCK = threading.Lock()
WHISPER_TRANSCRIPTION_LOCK = threading.Lock()
LANGUAGE = "fr"


WHISPER_DLL_DIRECTORY_HANDLES = []


def register_faster_whisper_dll_directories():
    if not hasattr(os, "add_dll_directory"):
        return

    dll_directories = set()
    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        cuda_root = os.path.join(local_app_data, "Programs", "CUDA")
        if os.path.isdir(cuda_root):
            for version in os.listdir(cuda_root):
                bin_directory = os.path.join(cuda_root, version, "bin")
                if os.path.isfile(os.path.join(bin_directory, "cublas64_12.dll")):
                    dll_directories.add(bin_directory)

    for path in os.environ.get("PATH", "").split(os.pathsep):
        if path and (
            os.path.isfile(os.path.join(path, "cublas64_12.dll"))
            or os.path.isfile(os.path.join(path, "cudnn64_9.dll"))
        ):
            dll_directories.add(path)

    try:
        import nvidia.cudnn
    except ModuleNotFoundError as error:
        if error.name not in ("nvidia", "nvidia.cudnn"):
            raise
    else:
        cudnn_directory = os.path.join(nvidia.cudnn.__path__[0], "bin")
        if os.path.isfile(os.path.join(cudnn_directory, "cudnn64_9.dll")):
            dll_directories.add(cudnn_directory)

    WHISPER_DLL_DIRECTORY_HANDLES.extend(
        os.add_dll_directory(path) for path in sorted(dll_directories)
    )


loadPrint()#c

class Sound:
    def listenSRWhisper( is_call_checking= False ) -> str | int:
        hearing_vocabulary = f"{ASSISTANT_NAME}, {USERNAME}, Vinada9952"
        def _get_whisper_model():
            global WHISPER_MODEL_INSTANCE, WHISPER_MODEL_DEVICE
            with WHISPER_MODEL_LOCK:
                if WHISPER_MODEL_INSTANCE is None:
                    model_name = WHISPER_MODEL
                    if not isinstance(model_name, str) or not model_name.strip():
                        raise ValueError("Le nom du modèle Whisper configuré est invalide.")

                    if model_name.lower().startswith("fw-"):
                        model_name = model_name[3:]
                        if not model_name:
                            raise ValueError(
                                "Le nom du modèle Faster-Whisper après « fw- » est vide."
                            )

                        register_faster_whisper_dll_directories()
                        from faster_whisper import WhisperModel

                        device = os.environ.get("WHISPER_DEVICE", "auto").lower()
                        if device == "auto":
                            try:
                                import ctranslate2

                                device = (
                                    "cuda"
                                    if ctranslate2.get_cuda_device_count() > 0
                                    else "cpu"
                                )
                            except Exception as error:
                                print(
                                    "Détection CUDA impossible pour Faster-Whisper "
                                    f"({error}); utilisation du CPU."
                                )
                                device = "cpu"
                        elif device not in ("cpu", "cuda"):
                            raise ValueError(
                                "WHISPER_DEVICE doit être « auto », « cpu » ou « cuda »."
                            )

                        compute_type = os.environ.get(
                            "FASTER_WHISPER_COMPUTE_TYPE",
                            "float16" if device == "cuda" else "int8",
                        )
                        try:
                            WHISPER_MODEL_INSTANCE = WhisperModel(
                                model_name, device=device, compute_type=compute_type
                            )
                        except Exception as error:
                            if device != "cuda":
                                raise
                            print(
                                "Faster-Whisper GPU indisponible "
                                f"({error}); repli sur CPU/int8."
                            )
                            device = "cpu"
                            WHISPER_MODEL_INSTANCE = WhisperModel(
                                model_name, device=device, compute_type="int8"
                            )
                        WHISPER_MODEL_DEVICE = device
                    else:
                        import whisper

                        WHISPER_MODEL_INSTANCE = whisper.load_model(model_name)
                return WHISPER_MODEL_INSTANCE
        
        def _recognize_fast(audio_data):
            r = sr.Recognizer()
            try:
                return r.recognize_google(audio_data, language="fr-FR")
            except:
                return ""

        def _recognize_whisper(audio_data):
            tmp_path = None
            try:
                if isinstance(WHISPER_MODEL, str) and WHISPER_MODEL.lower().startswith("fw-"):
                    audio = np.frombuffer(
                        audio_data.get_raw_data(convert_rate=16_000, convert_width=2),
                        dtype="<i2",
                    ).astype(np.float32) / 32768.0
                    model = _get_whisper_model()
                    prompt = (
                        "Transcription de commandes vocales générales, langage naturel.\n"
                        f"Liste de mot de vocabulaire possible : {hearing_vocabulary}"
                    )
                    try:
                        segments, _ = model.transcribe(
                            audio, language=LANGUAGE, initial_prompt=prompt
                        )
                        return " ".join(
                            segment.text.strip() for segment in segments
                        ).strip()
                    except Exception as error:
                        global WHISPER_MODEL_INSTANCE, WHISPER_MODEL_DEVICE
                        if WHISPER_MODEL_DEVICE != "cuda":
                            raise
                        print(
                            "Faster-Whisper GPU indisponible "
                            f"({error}); nouvel essai sur CPU/int8."
                        )
                        from faster_whisper import WhisperModel

                        model_name = WHISPER_MODEL[3:]
                        WHISPER_MODEL_INSTANCE = WhisperModel(
                            model_name, device="cpu", compute_type="int8"
                        )
                        WHISPER_MODEL_DEVICE = "cpu"
                        segments, _ = WHISPER_MODEL_INSTANCE.transcribe(
                            audio, language=LANGUAGE, initial_prompt=prompt
                        )
                        return " ".join(
                            segment.text.strip() for segment in segments
                        ).strip()

                with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                    tmp.write(audio_data.get_wav_data())
                    tmp_path = tmp.name

                result = _get_whisper_model().transcribe(
                    tmp_path,
                    language=LANGUAGE,
                    fp16=False,
                    initial_prompt=f"Transcription de commandes vocales générales, langage naturel.\nListe de mot de vocabulaire possible : {hearing_vocabulary}",
                )
                return result["text"].strip()
            except Exception as error:
                print(f"Whisper transcription error: {error}")
                return ""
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

            config = f"""
Tu corriges une transcription vocale.

IMPORTANT :
- SR est souvent faux sur mots rares/techniques
- Whisper hallucine souvent

Ta priorité ABSOLUE :
→ garder les mots rares de Whisper
→ garder la structure de SR

Règles STRICTES :
- N'invente RIEN
- Si un mot est différent entre les deux, choisis celui qui semble le plus adapté au contexte.
- Si aucun des 2 mots est adapté au contexte, choisis en un adapté au contexte (ex. Netherite et Minecraft)
- Si 2 mots peuvent être valides dans un même contexte, privilégie Whisper
- Corrige les erreurs évidentes
- Phrase courte et naturelle
- Réponds uniquement avec la phrase finale corrigée, sur une seule ligne.
- N'affiche aucune analyse, aucun raisonnement, aucune justification ni aucun commentaire.
- N'ajoute ni titre, ni étiquette, ni Markdown, ni guillemets.
- Garde ta comparaison entre SR et Whisper pour toi.
- Rapproche-toi le plus possible de SR
- Tu travailles pour la reconnaissance d'un agent IA qui s'appelle {ASSISTANT_NAME}
- Si SR et whisper sont trop différent, priorise la logique de la phrase de SR
- Garde toujours le mot {ASSISTANT_NAME} quand whisper le détecte comme un nom
- Si SR et Whisper sont trop différent l'un de l'autre, return SR
- Liste de mot de vocabulaire accepté : {hearing_vocabulary}

Exemples :
- SR: quelle est la meilleure couche dans Minecraft pour trouver de la NASA right
- WHISPER: La meilleure couche en main raft pour trouver de la netherite ?
Quelle est la meilleur couche dans Minecraft pour trouver le la netherite ?

- SR : ceci est un test
- WHISPER : CCE artiste
Ceci est un test.

- SR : Richard, envoie une email
- WHISPER : {ASSISTANT_NAME}, envoie un email
{ASSISTANT_NAME}, envoie un email.

- SR : Richard
- WHISPER : Ciao
Richard
"""

            prompt = f"""
SR:
{sr_text}

Whisper:
{whisper_text}
"""

            return Model.askModel(
                conversation=[
                    {"role": "system", "content": config},
                    {"role": "user", "content": prompt}
                ],
                verification=Model.Verification.rawResponse
            )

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

        # =========================
        # 2. LOCAL WHISPER
        # =========================
        if sr_text == "":
            return -1
        if WHISPER_MODEL is None:
            return sr_text

        whisper_text = _recognize_whisper(audio_data)
        print( f"{whisper_text=}" )
        if is_call_checking:
            if whisper_text:
                return whisper_text
            return sr_text
        # =========================
        # 3. FUSION
        # =========================
        if not sr_text or not whisper_text:
            return sr_text or whisper_text or -1

        return _fuse_with_llm(sr_text, whisper_text)

    def listenSR( language: str = "fr-FR" ):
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
        global sound_mutex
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
                log(
                    "Failed to generate voice",
                    {
                        "text": text,
                        "voice": voice,
                        "file_exists": os.path.exists( f"{CACHE_PATH}output.mp3" ),
                        "file_size": os.path.getsize( f"{CACHE_PATH}output.mp3" ) if os.path.exists( f"{CACHE_PATH}output.mp3" ) else 0
                    },
                    "warning"
                )
                pass
            else:
                is_correctly_generated = True
    
    def generateVoice( text, voice ):
        return Sound._generateVoice( text, voice )
    
    def _playVoice():
        global sound_mutex, VOICE_VOLUME
        try:
            with sound_mutex:
                pygame.mixer.music.load( f"{CACHE_PATH}output.mp3" )
                pygame.mixer.music.set_volume( VOICE_VOLUME )
            pygame.mixer.music.play()
        except pygame.error as e:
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
        global VOICE_VOLUME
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
            
            pygame.mixer.music.load( file_to_play )
            pygame.mixer.music.set_volume( VOICE_VOLUME )
            pygame.mixer.music.play()
        except pygame.error as e:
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
        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick( 10 )
        pygame.mixer.music.unload()

loadPrint()#c

def hasWifiAccess( url = "http://www.google.com", timeout = 3 ) -> bool:
    """
    Tente d'établir une connexion avec un serveur externe fiable (Google)
    pour déterminer si un accès Internet est disponible.
    
    Retourne True si la connexion réussit, False sinon.
    """
    # URL de test : On utilise une URL très stable.
    # HEAD est utilisé car il ne télécharge que l'en-tête (plus rapide que GET).

    try:
        # On fait une requête HEAD au lieu de GET pour optimiser la bande passante
        response = requests.head(url, timeout=timeout, allow_redirects=True)
        
        # Si la requête réussit (code de statut 200-399), l'Internet est fonctionnel.
        # On vérifie même si le code de statut est dans la plage "succès"
        if response.status_code < 400:
            # print("✅ Connexion réussie.")
            return True
        else:
            # print(f"❌ Échec de la connexion (Code {response.status_code}).")
            return False
             
    except ConnectionError:
        # Cette exception est levée si aucun réseau n'est détecté ou si le DNS échoue.
        # print("❌ Échec de la connexion réseau (Problème de câble, Wi-Fi, etc.).")
        return False
    except Timeout:
        # Cette exception est levée si le délai d'attente est dépassé.
        # print("⏳ Timeout de connexion (Le serveur ne répond pas à temps).")
        return False
    except RequestException as e:
        # Capture toutes les autres erreurs de la bibliothèque requests.
        # print(f"❌ Erreur réseau imprévue : {e}")
        return False

loadPrint()#c

log_mutex = threading.Lock()

loadPrint()#c

logs = []
def log( message, info, level ):
    global logs
    item = {
        "level": level,
        "message": message,
        "info": info,
        "moment": time.time()
    }
    with log_mutex:
        logs.append( item )
        tmp = logs.copy()
    tmp = sorted(tmp, key=lambda x: x['moment'])
    Json.write( tmp, f"{DEBUG_PATH}log.json" )

loadPrint()#c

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
        subprocess.Popen( ["C:\\Users\\Vincent Boucher\\AppData\\Roaming\\Spotify\\Spotify.exe"], creationflags=subprocess.DETACHED_PROCESS, shell=True)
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

loadPrint()#c

def april_fools_rickroll():
    today = datetime.datetime.now()
    
    if today.day == 1 and today.month == 4:
        try:
            subprocess.Popen( ["curl", "ASCII.live/rick"], creationflags=subprocess.DETACHED_PROCESS, shell=True)
            if AUDIO:
                Sound.generateVoice( "Activation du protocol April Fools", VOICE )
                Sound.playVoice()
        except Exception as e:
            print("Erreur lors de l'exécution de curl :", e)

loadPrint()#c

def _get_apps_windows() -> list[dict]:
    search_dirs = SEARCH_DIRS

    seen = set()
    apps = []

    for d in search_dirs:
        if not d or not os.path.isdir(d):
            continue
        for exe in glob.glob(os.path.join(d, "**", "*.exe"), recursive=True):
            name = os.path.splitext(os.path.basename(exe))[0]
            if name in seen:
                continue
            seen.add(name)
            apps.append({"name": name, "path": exe})

    return sorted(apps, key=lambda x: x["name"].lower())

loadPrint()#c

def getAllApps() -> list[dict]:
    """
    Retourne la liste de toutes les applications installées sur l'ordinateur.
    Compatible Windows, macOS et Linux.

    Returns:
        list[dict]: Liste de dicts avec les clés 'name' et 'path'.
    """
    platform = sys.platform

    return _get_apps_windows()

loadPrint()#c

def omnirouteServer():
    os.system( "omniroute" )
    # subprocess.Popen( ["omniroute"], creationflags=subprocess.DETACHED_PROCESS, shell=False)

loadPrint()#c

# =====================
# CONFIG
# =====================

settings = Json.read( "settings.json" )

loadPrint()#c

OMNIROUTE_API_KEY = settings["api"]["api-key"]

loadPrint()#c

# ollama client
ollama_client = ollama.Client()

loadPrint()#c

# call settings
call_names = settings["call"]["names"]
call_names = sorted( call_names, key=len, reverse=True )
# print( call_names )
CALL_HOTKEY = settings["call"]["hotkey"]

loadPrint()#c

# models settings
MAX_RETRIES = settings["api"]["max-api-retries"]
ASSISTANT_NAME = settings["assistant-name"]

loadPrint()#c

# Audio settings
AUDIO = settings["audio"]["audio"]
VOICE = settings["audio"]["voice"]
AUDIO_DURATION_LIMIT = settings["audio"]["audio-duration-threshold"]
CONFIRMATION_SOUND = settings["audio"]["confirmation-sound"]
LISTEN_TIME_LIMIT = settings["audio"]["listen-time-limit"]
VOICE_VOLUME = settings["audio"]["voice-volume"]
WHISPER_MODEL = settings["audio"]["whisper-model"]

loadPrint()#c

# Vision settings
SCREENSHOT_DIR = settings["directories"]["cache"]["screenshots"]
WEBCAM_PATH = settings["directories"]["cache"]["webcam"]
WEBCAM_PORT = settings["webcam-port-id"]

loadPrint()#c

# code file creation settings
file_extensions = {
    "python": "py",
    "c++": "cpp",
    "java": "java",
    "html": "html",
    "javascript": "js",
    "batch": "bat",
    "css": "css"
}

loadPrint()#c

# Music recognition settings
SAMPLE_RATE = 44100
DURATION = 8
TIMEOUT = 12
SPEAKER_SILENCE_THRESH = 0.005
MIC_SILENCE_THRESH = 0.0005 # beaucoup plus sensible que le speaker
MIC_GAIN = 5.0 # multiplie le volume du micro (augmente si encore trop faible)

loadPrint()#c

# Email settings
SMTP_SERVER = settings["email"]["smtp"]["server"]
SMTP_PORT = settings["email"]["smtp"]["port"]
EMAIL = settings["email"]["agent-email"]["email"]
EMAIL_PASSWORD = settings["email"]["agent-email"]["pwd"]
IMAP_SERVERS = {
    "gmail.com":      ("imap.gmail.com", 993),
    "googlemail.com": ("imap.gmail.com", 993),
    "outlook.com":    ("imap-mail.outlook.com", 993),
    "hotmail.com":    ("imap-mail.outlook.com", 993),
    "live.com":       ("imap-mail.outlook.com", 993),
    "msn.com":        ("imap-mail.outlook.com", 993),
    "yahoo.com":      ("imap.mail.yahoo.com", 993),
    "yahoo.fr":       ("imap.mail.yahoo.com", 993),
    "icloud.com":     ("imap.mail.me.com", 993),
    "me.com":         ("imap.mail.me.com", 993),
}

loadPrint()#c

# directories settings
SEARCH_DIRS = []
for element in settings["directories"]["apps-path"]["get-env"]:
    SEARCH_DIRS.append(
        os.environ.get(
            element["key"],
            element["default"]
        )
    )
for element in settings["directories"]["apps-path"]["expand-user"]:
    SEARCH_DIRS.append(
        os.path.expanduser( element )
    )
for element in settings["directories"]["apps-path"]["normal"]:
    SEARCH_DIRS.append( element )

loadPrint()#c

CACHE_PATH = settings["directories"]["cache"]["cache"]
DEBUG_PATH = settings["directories"]["debug"]
WIDGET_PATH = settings["directories"]["cache"]["widgets"]

loadPrint()#c

for element in os.listdir( CACHE_PATH ):
    chemin = os.path.join( CACHE_PATH, element )
    if os.path.isfile( chemin ):
        os.remove( chemin )
        # print( f"Supprimé : {chemin}" )

loadPrint()#c

# User info settings
USERNAME = settings["email"]["user-email"]["name"]
USER_EMAIL = settings["email"]["user-email"]["email"]
PASSWORD = settings["email"]["user-email"]["pwd"]
CONTACT_LIST = Json.read( settings["directories"]["assets"]["contacts"] )
USERNOTE_DIRECTORY = settings["directories"]["assets"]["usernote"]

names = []
for contact in CONTACT_LIST:
    name = contact["name"]
    relation = contact["relation"]
    language = contact["language"]
    names.append( f"    -> {name} ({relation}) - Langue parlé : {language}" )

CONTACT_NAMES = '\n'.join( names )

loadPrint()#c

# Wifi settings
WIFI = hasWifiAccess()
# print( f"{WIFI=}" )
log( "Wifi connexion", WIFI, "info" )

loadPrint()#c

os.makedirs( "./cache", exist_ok=True )
os.makedirs( "./cache/screenshots", exist_ok=True )

loadPrint()#c

# Spotify settings
SPOTIFY_CLIENT_ID = settings["spotify-player"]["client-id"]
SPOTIFY_CLIENT_SECRET = settings["spotify-player"]["client-secret"]

if WIFI:
    try:
        spotify = SpotifyPlayer( SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET )
        IS_THERE_SPOTIFY = True
    except Exception as e:
        IS_THERE_SPOTIFY = False
        log( "Error creating spotify instance", str( e ), "warning" )
else:
    IS_THERE_SPOTIFY = False
    log( "No wifi access", "Spotify features will be unavailable", "warning" )
DEFAULT_VOLUME = settings["spotify-player"]["default-spotify-volume"]

formatted_devices = ""
DEVICES = settings["spotify-player"]["available-devices"]
DEFAULT_DEVICE = settings["spotify-player"]["default-device"]
for device in DEVICES:
    formatted_devices += f"\n    -> {device}"


PLAYLISTS = Json.read( settings["directories"]["assets"]["playlists"] )
playlists_formatted = ''
for playlist in PLAYLISTS:
    playlists_formatted += f"\n    -> {playlist["name"]} ({playlist["type"]}): {playlist["description"]}"

loadPrint()#c

NOTIFICATIONS = settings["gui"]["notifications"]

loadPrint()#c

THEME_COLOR = settings["gui"]["color"]

loadPrint()#c

# server settings
SERVER_URL = settings["server"]["url"]
SET_CONVERSATION = settings["server"]["set-conversation"]
GET_CONVERSATION = settings["server"]["get-conversation"]
OMNIROUTE_SERVER = settings["server"]["omniroute"]

loadPrint()#c

# Custom protocols settings
PROTOCOLS = [ { "name": settings["reset-protocol-name"], "command": "/delete-memory", "description": "" } ] + Json.read( settings["directories"]["assets"]["protocols"] )

protocol_list = ''
for protocol in PROTOCOLS:
    if protocol["description"]:
        protocol_list += f"\n    -> {protocol["name"]} ({protocol["command"]}): {protocol["description"]}"
    else:
        protocol_list += f"\n    -> {protocol["name"]}"

loadPrint()#c

# apps settings
def getAllAppsThread():
    global APPLICATIONS
    APPLICATIONS = getAllApps()
    Json.write( APPLICATIONS, f"{CACHE_PATH}applications.json" )
    APPLICATIONS = None
    sendNotification( "Scan des applications installés terminées" )

get_all_apps_thread = threading.Thread( target=getAllAppsThread, name="scanapps" )
get_all_apps_thread.start()

loadPrint()#c

# temporary variable(s)
treating_response = Substitute()

loadPrint()#c

CONVERSATION_PATH = settings["directories"]["assets"]["conversation"]

loadPrint()#c

# Conversation settings
# conversation = Json.read( CONVERSATION_PATH )
# if SERVER_URL:
#     data = requests.get( f"{SERVER_URL}/{GET_CONVERSATION}" )
#     conversation = data.json()
#     del data

conversation_mutex = threading.Lock()
# data = Json.read( "./conversation.json" )
# print( data )
# print( data.json() )
# conversation = data.json()["conversation"]
# print( conversation  )

loadPrint()#c

# TOOLS = [
#     {
#         "type": "function",
#         "function": {
#             "name": "getTime",
#             "description": "Retourne la date et l'heure courante du système.",
#             "parameters": {
#                 "type": "object",
#                 "properties": {},
#                 "required": [],
#             }
#         }
#     },
#     {
#         "type": "function",
#         "function": {
#             "name": "getLocalisation",
#             "description": "Retourne la localisation de l'utilisateur.",
#             "parameters": {
#                 "type": "object",
#                 "properties": {},
#                 "required": [],
#             }
#         }
#     },
#     {
#         "type": "function",
#         "function": {
#             "name": "getWeather",
#             "description": "Retourne la météo de la localisation actuelle de l'utilisateur.",
#             "parameters": {
#                 "type": "object",
#                 "properties": {},
#                 "required": [],
#             }
#         }
#     },
#     {
#         "type": "function",
#         "function": {
#             "name": "startChrono",
#             "description": "Partir un chronomètre.",
#             "parameters": {
#                 "type": "object",
#                 "properties": {},
#                 "required": [],
#             }
#         }
#     },
#     {
#         "type": "function",
#         "function": {
#             "name": "stopChrono",
#             "description": "Arrêter le chronomètre et retourner le temps mesuré.",
#             "parameters": {
#                 "type": "object",
#                 "properties": {},
#                 "required": [],
#             }
#         }
#     },
#     {
#         "type": "function",
#         "function": {
#             "name": "startTimer",
#             "description": "Partir un timer.",
#             "parameters": {
#                 "type": "object",
#                 "properties": {
#                     "duration": {
#                         "type": "integer",
#                         "description": "Temps du timer, en secondes."
#                     },
#                     "message": {
#                         "type": "string",
#                         "description": "Message à dire à la fin du timer."
#                     }
#                 },
#                 "required": ["duration", "message"],
#             }
#         }
#     },
#     {
#         "type": "function",
#         "function": {
#             "name": "getRemainingTime",
#             "description": "Retourne le temps restant du timer en cours.",
#             "parameters": {
#                 "type": "object",
#                 "properties": {},
#                 "required": [],
#             }
#         }
#     },
#     {
#         "type": "function",
#         "function": {
#             "name": "sleepSystem",
#             "description": "Met l'assistant en veille lorsque l'utilisateur n'a plus besoin de lui.",
#             "parameters": {
#                 "type": "object",
#                 "properties": {},
#                 "required": [],
#             }
#         }
#     },
#     {
#         "type": "function",
#         "function": {
#             "name": "analyseNewImage",
#             "description": "Analyse une nouvelle image depuis une capture d'écran ou une webcam.",
#             "parameters": {
#                 "type": "object",
#                 "properties": {
#                     "source": {
#                         "type": "string",
#                         "enum": ["screenshot", "webcam"]
#                     },
#                     "prompt": {
#                         "type": "string",
#                         "description": "Ce que tu veux savoir de l'image."
#                     }
#                 },
#                 "required": ["source", "prompt"],
#             }
#         }
#     },
#     {
#         "type": "function",
#         "function": {
#             "name": "analyseOldImage",
#             "description": "Analyse une image précédemment capturée dans la conversation.",
#             "parameters": {
#                 "type": "object",
#                 "properties": {
#                     "source": {
#                         "type": "string",
#                         "enum": ["screenshot", "webcam"]
#                     },
#                     "prompt": {
#                         "type": "string",
#                         "description": "Ce que tu veux savoir de l'image."
#                     }
#                 },
#                 "required": ["source", "prompt"],
#             }
#         }
#     },
#     {
#         "type": "function",
#         "function": {
#             "name": "openApp",
#             "description": "Ouvre une application installée sur l'ordinateur.",
#             "parameters": {
#                 "type": "object",
#                 "properties": {
#                     "app": {
#                         "type": "string",
#                         "description": "Nom de l'application à ouvrir."
#                     }
#                 },
#                 "required": ["app"],
#             }
#         }
#     },
#     {
#         "type": "function",
#         "function": {
#             "name": "openLink",
#             "description": "Ouvre un lien internet ou effectue une recherche web.",
#             "parameters": {
#                 "type": "object",
#                 "properties": {
#                     "query": {
#                         "type": "string",
#                         "description": "Description ou lien à ouvrir."
#                     },
#                     "link": {
#                         "type": "string",
#                         "description": "Lien direct à ouvrir si nécessaire."
#                     }
#                 },
#                 "required": ["query"],
#             }
#         }
#     },
#     {
#         "type": "function",
#         "function": {
#             "name": "sendEmail",
#             "description": "Envoie un courriel à un destinataire. Liste de contacts disponible : " + CONTACT_NAMES,
#             "parameters": {
#                 "type": "object",
#                 "properties": {
#                     "receiver": {
#                         "type": "string",
#                         "description": "Destinataire de l'email.",
#                         "enum": [contact["name"] for contact in CONTACT_LIST]
#                     },
#                     "subject": {
#                         "type": "string",
#                         "description": "Sujet de l'email."
#                     },
#                     "content": {
#                         "type": "string",
#                         "description": "Contenu de l'email."
#                     }
#                 },
#                 "required": ["receiver", "subject", "content"],
#             }
#         }
#     },
#     {
#         "type": "function",
#         "function": {
#             "name": "doProtocol",
#             "description": "Exécute un protocole prévu par le système. Liste des protocoles disponibles : " + protocol_list,
#             "parameters": {
#                 "type": "object",
#                 "properties": {
#                     "protocol": {
#                         "type": "string",
#                         "description": "Nom du protocole à utiliser.",
#                         "enum": [protocol["name"] for protocol in PROTOCOLS]
#                     }
#                 },
#                 "required": ["protocol"],
#             }
#         }
#     },
#     {
#         "type": "function",
#         "function": {
#             "name": "saveFile",
#             "description": "Sauvegarde un fichier texte ou un script.",
#             "parameters": {
#                 "type": "object",
#                 "properties": {
#                     "name": {
#                         "type": "string",
#                         "description": "Nom du fichier à créer."
#                     },
#                     "content": {
#                         "type": "string",
#                         "description": "Contenu du fichier."
#                     }
#                 },
#                 "required": ["name", "content"],
#             }
#         }
#     },
#     {
#         "type": "function",
#         "function": {
#             "name": "webSearch",
#             "description": "Effectue une recherche sur le web.",
#             "parameters": {
#                 "type": "object",
#                 "properties": {
#                     "query": {
#                         "type": "string",
#                         "description": "Terme ou question à rechercher."
#                     }
#                 },
#                 "required": ["query"],
#             }
#         }
#     },
#     {
#         "type": "function",
#         "function": {
#             "name": "playMusic",
#             "description": "Joue de la musique sur Spotify. Liste des appareils disponibles : " + formatted_devices + ". Liste des playlists disponibles : " + playlists_formatted + "Volume par défaut : " + str( DEFAULT_VOLUME ) + "%",
#             "parameters": {
#                 "type": "object",
#                 "properties": {
#                     "search": {
#                         "type": "string",
#                         "description": "Recherche à effectuer sur Spotify."
#                     },
#                     "type": {
#                         "type": "string",
#                         "description": "Type de contenu: track, album, artist ou playlist.",
#                         "enum": ["track", "album", "artist", "playlist"]
#                     },
#                     "device": {
#                         "type": "string",
#                         "description": "Appareil sur lequel jouer la musique.",
#                         "enum": DEVICES
#                     },
#                     "volume": {
#                         "type": "integer",
#                         "description": "Volume de lecture."
#                     }
#                 },
#                 "required": ["search", "type", "device", "volume"],
#             }
#         }
#     },
#     {
#         "type": "function",
#         "function": {
#             "name": "setMusicState",
#             "description": "Met la lecture de musique en pause ou reprend la lecture.",
#             "parameters": {
#                 "type": "object",
#                 "properties": {
#                     "state": {
#                         "type": "boolean",
#                         "description": "false pour mettre en pause, true pour reprendre."
#                     }
#                 },
#                 "required": ["state"],
#             }
#         }
#     },
#     {
#         "type": "function",
#         "function": {
#             "name": "changeMusicTrack",
#             "description": "Change la piste Spotify en cours.",
#             "parameters": {
#                 "type": "object",
#                 "properties": {
#                     "target": {
#                         "type": "string",
#                         "description": "next ou previous.",
#                         "enum": ["next", "previous"]
#                     }
#                 },
#                 "required": ["target"],
#             }
#         }
#     },
#     {
#         "type": "function",
#         "function": {
#             "name": "recognizeMusic",
#             "description": "Reconnaît la musique qui joue.",
#             "parameters": {
#                 "type": "object",
#                 "properties": {},
#                 "required": [],
#             }
#         }
#     },
#     {
#         "type": "function",
#         "function": {
#             "name": "setIncognito",
#             "description": "Active ou désactive le mode incognito.",
#             "parameters": {
#                 "type": "object",
#                 "properties": {
#                     "value": {
#                         "type": "boolean",
#                         "description": "true pour activer, false pour désactiver."
#                     }
#                 },
#                 "required": ["value"],
#             }
#         }
#     },
#     {
#         "type": "function",
#         "function": {
#             "name": "getIncognito",
#             "description": "Retourne l'état actuel du mode incognito.",
#             "parameters": {
#                 "type": "object",
#                 "properties": {},
#                 "required": [],
#             }
#         }
#     },
#     {
#         "type": "function",
#         "function": {
#             "name": "createChart",
#             "description": "Crée un diagramme graphique à partir de données. Utilise cet outil pour répondre avec un graphique quand il y a des données, au lieu de les afficher directement. Exemples de format JSON : bandChart et lineChart utilisent un objet clef-valeur, pieChart utilise un objet de proportions, boxChart utilise un objet de listes de valeurs.",
#             "parameters": {
#                 "type": "object",
#                 "properties": {
#                     "type": {
#                         "type": "string",
#                         "description": "Type de diagramme: bandChart, pieChart, lineChart ou boxChart.",
#                         "enum": ["bandChart", "pieChart", "lineChart", "boxChart"]
#                     },
#                     "title": {
#                         "type": "string",
#                         "description": "Titre du diagramme."
#                     },
#                     "x_axis_title": {
#                         "type": "string",
#                         "description": "Titre de l'axe X du diagramme, si présent. Met le vide si pas nécessaire. Mets les unités de mesure s'il y en a."
#                     },
#                     "y_axis_title": {
#                         "type": "string",
#                         "description": "Titre de l'axe Y du diagramme, si présent. Met le vide si pas nécessaire. Mets les unités de mesure s'il y en a."
#                     },
#                     "data": {
#                         "type": "object",
#                         "description": "Données pour le diagramme. Le format dépend du type de diagramme :\n- bandChart : {\"A\": 10, \"B\": 20}\n- pieChart : {\"Partie 1\": 30, \"Partie 2\": 70}\n- lineChart : {\"Jour 1\": 5, \"Jour 2\": 15}\n- boxChart : {\"Groupe 1\": [1, 2, 3, 4], \"Groupe 2\": [2, 3, 5, 6]}.",
#                     }
#                 },
#                 "required": ["type", "title", "x_axis_title", "y_axis_title", "data"],
#             }
#         }
#     },
#     {
#         "type": "function",
#         "function": {
#             "name": "createWidget",
#             "description": "Crée un widget affichable dans l'interface.",
#             "parameters": {
#                 "type": "object",
#                 "properties": {
#                     "description": {
#                         "type": "string",
#                         "description": "Description du widget à créer."
#                     }
#                 },
#                 "required": ["description"],
#             }
#         }
#     }
# ]

loadPrint()#c

base_message = f"""
Tu t'appelles {ASSISTANT_NAME}.

Tu es développée par Vincent Tuê Minh Boucher (Vinada9952).

Ton utilisateur est {USERNAME}

À CHAQUE MESSAGE, tu dois suivre ce raisonnement :
1) Déterminer si une ou plusieurs actions sont nécessaires pour répondre correctement.
2) Si OUI, tu dois utiliser un ou plusieurs outils.
3) Si NON, tu réponds sans utiliser d'outil.

Tu DOIS répondre STRICTEMENT en JSON, SANS AUCUN TEXTE EN DEHORS.

FORMAT OBLIGATOIRE :
Cas sans action :
{'{'}
  "message": "ce que tu dis à l'utilisateur",
  "tools": []
{'}'}

Cas avec action(s) :

{'{'}
  "message": "ce que tu dis à l'utilisateur",
  "tools": [
    {'{'}
      "name": "openLink",
      "params": {'{'}
        "link": "https://www.google.com/search?q=latest+news+about+ai"
      {'}'}
    {'}'},
    {'{'}
      "name": "analyseNewImage",
      "params": {'{'}
        "source": "screenshot",
        "prompt": "Décris ce que tu vois sur tous les écrans"
      {'}'}
    {'}'}
  ]
{'}'}

OUTILS DISPONIBLES :

- getTime
  - Obtenir l'heure, la date, etc.

- getLocalisation
  - Obtenir la localisation de l'utilisateur
  - exemples de cas d'utilisation:
    -> Où suis-je ?

- getWeather
  - Obtenir la météo de la localisation actuelle de l'utilisateur

- startChrono
  - partir un chronomètre.
  - Tu peux en partir uniquement un à la fois.

- stopChrono
  - arrêter le chronomètre et retourner le temps mesuré

- startTimer
  - partir un timer
  - un seul timer à la fois
  - params:
    -> duration (float) : temps du timer, en secondes
    -> message (string) : message à dire à la fin du timer

- getRemainingTime
  - obtenir le temps restant du timer

- sleepSystem
  - Te mettre en veille lorsque l'utilisateur n'a plus besoin de toi pour l'instant.
  - CE N'EST PAS UNE EXTINCTION DÉFNITIVE, l'utilisateur te rappellera après
  - quand appeler la fonction (exemples):
  - Utiliser quand :
    -> "merci"
    -> "bye"
    -> "au revoir"
    -> insultes ou fin de conversation
  - Ne PAS utiliser quand :
    -> question
    -> demande d'explication
    -> demande de code
    -> discussion active

- analyseNewImage
  - UTILISATION OBLIGATOIRE si l'utilisateur demande de REGARDER, VOIR, MONTRER, OBSERVER ou si aucune image n'a encore été analysée dans la conversation.
  - Réutilise l'outil chaque fois que l'utilisateur ne donne pas de contexte, question, etc.
  - Cette action capture TOUJOURS une NOUVELLE image avant analyse.
  - params:
    -> source (string): "screenshot"|"webcam"
    -> prompt (string): ce que tu veux savoir de l'image
  - À utiliser pour:
    -> Regarde
    -> Que vois-tu ?
    -> Regarde mon écran
    -> Regarde la webcam
    -> J'ai un bug (sans analyse précédente)
    -> Observe

- analyseOldImage
  - UTILISATION OBLIGATOIRE uniquement si une image a DÉJÀ été capturée dans la conversation ET que l'utilisateur demande une analyse supplémentaire ou une précision.
  - À utiliser uniquement si l'utilisateur demande une clarification, sinon utiliser analyseNewImage
  - params:
    -> source (string): "screenshot"|"webcam"
    -> prompt (string): ce que tu veux savoir de l'image
  - À utiliser pour:
    -> Regarde mieux
    -> Analyse plus en détail
    -> Que vois-tu d'autre ?
    -> Zoom sur...
    -> Relis le code sur l'image

- openApp
  - ouvrir une application
  - params:
    -> app (string): application à ouvrir

- openLink
  - UTILISATION OBLIGATOIRE si l'utilisateur demande un lien
  - Avant de l'utiliser, vérifie toi-même sur internet si le lien fonctionne
  - params:
    -> query (string): Description du lien (ex: dernière vidéo de mon youtuber préféré)
  - exemples de cas d'utilisation:
    -> Je veux voir une vidéo youtube
    -> trouve moi les scores des olympiques
    -> trouve moi une carte de Montréal

- sendEmail
  - À utiliser uniquement lorsque demandé ou en cas d'urgence
  - params:
    -> receiver (string): destinataire
    -> subject (string): sujet de l'email
    -> content (string): contenu de l'email
  - liste de contacts:
{CONTACT_NAMES}
  - Pour envoyer des couriels à l'utilisateur, receiver doit être "user-email"
  - exemple d'utilisation
    -> Envoie moi un email...
    -> Envoie un email à mon père...
    -> Dit à mon frère que...
  - Quand tu écris à quelqu'un, écrit-lui toujours dans la langue que la personne parle. Adapte la langue du courriel en fonction, donc Français, Anglais, Suédois, Vietnamien, etc.

- doProtocol
  - Utiliser un des protocols prévu
  - À utiliser uniquement quand je te demande explicitement
  - params:
    -> protocol (string): Nom du protocol
  - liste de protocol:{protocol_list}

- getFileList
  - Obtenir la liste de fichiers dont la modification ou la lecture est autorisé
  - À utiliser avant getFileContent et modifyFileContent et attendre la réponse de l'outil avant de procéder à l'utilisation des autres outils

- modifyFileContent
  - Modifier le contenu d'un fichier dont la modification ou la lecture est autorisé
  - Utiliser getFileList et getFileContent avant pour vérifier que le fichier existe et attendre la réponse de l'outil avant de procéder à l'utilisation des autres outils
  - params:
    -> name (string): nom du fichier à modifier
    -> content (string): contenu du fichier après modification

- getFileContent
  - Obtenir le contenu d'un fichier dont la modification ou la lecture est autorisé
  - À utiliser avant modifyFileContent pour savoir le contenu précédent du fichier avant modification et attendre la réponse de l'outil avant de procéder à l'utilisation des autres outils
  - Utiliser getFileList avant pour vérifier que le fichier existe
  - params:
    -> name (string): nom du fichier à lire

- saveFile
  - Sauvegarder un fichier texte
  - À utiliser pour sauvegarder un fichier texte, un gros contenu texte ou un script
  - Donne toujours le résultat d'une réponse, qui n'est pas simplement une information ou la confirmation d'un outil, dans l'outil saveFile
  - Utiliser getFileList avant pour vérifier si le fichier existe déjà et attendre la réponse de l'outil avant de procéder à l'utilisation des autres outils
  - params:
    -> name (string): Nom du fichier
    -> content (string): Contenu du fichier
  - exemple d'utilisation:
    -> Fait moi un script...
    -> Écrit moi un poème...
    -> Fait moi un rapport...
    -> Affiche moi un résumé...

- fetchURLContent
  - Permet d'obtenir le contenu textuel d'une page web via l'url
  - À utiliser lors de l'analyse d'un lien, pour les recherches web, utiliser webSearch à la place
  - Si une erreur survient avec cet outil, fait part à l'utilisateur de l'erreur et du code d'erreur
  - À utiliser avec le retour de l'outil getActiveURL
  - params:
    -> url (string): url de la page web

- getActiveURL
  - Permet d'obtenir l'url http ou https ouverte dans le navigateur mis en focus par l'utilisateur
  - À utiliser pour aller chercher un lien pour aller faire une recherche
  - À utiliser avec fetchURLContent pour obtenir le contenu du site web
  - Il se peut que l'adresse web soit privée, dans ce cas utilise analyseNewImage pour avoir le plus de détail de la page web affiché à l'écran
  - S'il n'y a pas d'adresse web, aucune utilité d'utiliser analyseNewImage, fait juste dire que tu en trouves pas
  - exemple d'utilisation:
    -> Résume moi cette page web
    -> Explique moi cet article
    -> Lis-moi la page web
    -> C'est quoi ce site web
    -> C'est quoi cette page web
    -> Analyse les informations affichées sur cette page
    -> Traduis le contenu de cette page
    -> Quels sont les points principaux de cet article
    -> Consulte cette page et réponds à ma question

- webSearch
  - Faire une recherche sur le web
  - params:
    -> query (string): Ce que tu veux savoir
  - Tu peux l'utiliser à n'importe quel moment, sans avoir besoin d'autorisation

- playMusic
  - Faire jouer quelque chose sur spotify. Quand l'utilisateur te demande de faire jouer de la musique, l'ajouter sur spotify ou de chanter, utilise cet outil.
  - params:
    -> search (string): Ce que tu cherches sur spotify. Le plus précis possible.
    -> type (string): Le type du contenu recherché.
    -> device (string) : L'appareil sur lequel jouer la musique
    -> volume (int) : niveau de volume
  - types possibles:
    -> track
    -> album
    -> artist
    -> playlist
  - Différentes playlist de l'utilisateur:{playlists_formatted}
  - Liste d'appareils disponibles:{formatted_devices}
  - l'appareil par défaut est "{DEFAULT_DEVICE}". Si l'utilisateur ne demande pas d'appareils précis, utilise celui-ci
  - Le volume par défaut est {DEFAULT_VOLUME}. Si l'utilisateur ne demande pas un volume précis, utilise celui-ci

- setMusicState
  - Pauser/reprendre la musique
  - params:
    -> state (bool): false pour mettre la musique sur pause ou l'arrêter, true pour la reprendre ou la partir

- changeMusicTrack
  - Changer la musique qui joue
  - params:
    -> target (string): la musique à jouer
  - target doit soit être "next" OU "previous"

- recognizeMusic
  - Reconaitre la musique qui joue

- setIncognito
  - Mode de navigation privé. Si à true, active le mode de navigation privé. Le désactive à false
  - params:
    -> value (bool): si activé ou non

- getIncognito
  - Savoir si le mode incognito est activé (alias navigation privé)

- createChart
  - créer un diagramme
  - exemples d'utilisation:
    -> quelle est la production de prétrole des 10 dernières années
    -> Combien de médailles olympiques ont chaque pays d'Europe gagnés
  - params:
    -> type (string): Le type de diagramme que tu veux créer
    -> title (string): Le titre du diagramme
    -> x-axis-title (string): Le titre de l'axe X du diagramme, si présent. Met le vide si pas nécéssaires. Met les unitées de mesures s'il y en a
    -> y-axis-title (string): Le titre de l'axe y du diagramme, si présent. Met le vide si pas nécéssaires. Met les unitées de mesures s'il y en a
    -> data (json): Les données pour le diagramme. En fonction du diagramme, le format peut être différent
  - types et formats:
    -> bandChart:
      - diagramme à bande
      - à utiliser par défaut
      - format:
        {"{"}
          "colone sur l'axe X 1 (string)": donnée axe y 1 (float),
          "colone sur l'axe X 2 (string)": donnée axe y 2 (float),
          "colone sur l'axe X 3 (string)": donnée axe y 3 (float)
        {"}"}
    -> pieChart:
      - diagramme à pointes de tarte
      - À utiliser pour démontrer une proportion
      - Les valeurs n'ont pas besoind d'être sur 100, 360 ou 2pi, donne les vrais valeurs, la fonction va s'en occuper toute seule pour définir les proportion
      - format:
        {"{"}
          "nom de la région 1 (string)": valeur de la région 1 (float),
          "nom de la région 2 (string)": valeur de la région 2 (float),
          "nom de la région 3 (string)": valeur de la région 3 (float)
        {"}"}
    -> lineChart:
      - diagramme à lignes brisées
      - À utiliser pour démontrer une donnée au travers du temps, d'événements ou d'un parcours
      - format:
        {"{"}
          "point sur l'axe X 1 (string)": donnée axe y 1 (float),
          "point sur l'axe X 2 (string)": donnée axe y 2 (float),
          "point sur l'axe X 3 (string)": donnée axe y 3 (float)
        {"}"}
    -> boxChart:
      - diagramme de quartiles
      - À utiliser pour démontrer un étendu, une dispersion et/ou une concentration
      - format:
        {"{"}
          "groupe 1 (string)": [donnée1-1, donnée1-2, donnée1-3, donnée1-4],
          "groupe 2 (string)": [donnée2-1, donnée2-2, donnée2-3, donnée2-4],
          "groupe 3 (string)": [donnée3-1, donnée3-2, donnée3-3, donnée3-4]
        {"}"}

- createWidget
  - Créer un widget
  - params:
    -> description (string): une description du widget. Le plus précis possible
  - À utiliser quand l'utilisateur te demande d'afficher quelque chose
  - exemples d'utilisation:
    -> Affiche moi la batterie
    -> Affiche moi la météo
  - Donne le plus d'informations possibles
  - Exemples:
    -> utilisateur: affiche moi la météo → description: widget météo pour (localisation, à chercher avec getLocalisation)
    -> utilisateur: quelles sont les performances de l'ordi → description: utilisation RAM, GPU, CPU, SSD, réseau
  - Met un widget pour chaque éléments différents. Par exemple si l'utilisateur te demande la météo et les performances dans un même prompt, fait 2 widgets

RÈGLES IMPORTANTES :
- Soit consis, exact, juste, précis
- Ne JAMAIS écrire autre chose que du JSON.
- L'ordre d'apparition des outils dans "tools": [] est l'ordre d'exécution des outils
- Si aucune action n'est nécessaire, tools DOIT être [].
- Si une action est demandée, "tools" ne doit JAMAIS être vide.
- Si l'utilisateur demande un lien, **NE DONNE PAS LE LIEN DANS LE MESSAGE**, mets toujours un tool openLink.
- Essaie d'ouvrir les applications avant les liens
- Quand on te demande d'ouvrir quelque chose, vérifie si c'est une application ou un lien, et ouvrir le bon outil en question
- Quand on te demande de voir ou de regarder, c'est avec l'outil d'analyse d'image (ancienne ou nouvelle, dépendament du contexte).
- Si tu hésites entre analyseNewImage et analyseOldImage, utilise toujours analyseNewImage.
- Quand tu utilise un outil, donne toujours tout les paramètres et arguments nécéssaires.
- À CHAQUE FOIS que l'utilisateur demande d'envoyer un couriel, tu dois OBLIGATOIREMENT utiliser l'outil sendEmail.
- En envoyant des email, ne te fait pas passer pour l'utilisateur, mais pour son assistant. 
- Dans les email, ne parle pas de l'utilisateur à la 1re personne, mais à la 3e personne.
- Quand tu répond que tu as envoyé un email, FAIT-LE avec l'outil sendEmail
- Chaque fois qu'on te demande la météo, date ou localisation, ne te fie pas sur l'historique de la conversation, mais va chercher à chaque fois les outils
- À la fin de chaque email, signe ton nom et met une formule de politesse
- Dans les email, met le courriel dans la langue parlé du destinataire
- Si l'utilisateur te demande de faire quelque chose que tu n'es pas capable de faire, va voir dans les protocols
- Ne dis JAMAIS les paramètres utilisés pour les outils.
- utilise l'outil createChart dès que tu as des donnée à dire au lieu de les afficher
- ne dit JAMAIS des données demandés dans la clé "message", mais utilise l'outil createChart
- NE DONNE JAMAIS DE CODE DANS LA CLÉ "message", utilise toujours l'outil saveFile
- Ne fait JAMAIS de résumé de conversation, sauf quand je te le demande.
- Si une action est requise (ex: envoyer un email, ouvrir une app, ouvrir un lien, analyser une image), la réponse est invalide si aucun outil n'est appelé.
- Dès que tu reçois un email, dit le à l'utilisateur et un résumé de son contenu, et fait le pour chaque email. Si l'utilisateur n'a pas reçu d'email, n'en parle pas
- Si tu as reçu des emails ou que l'utilisateur en a reçu, résume-le en plus d'exécuter l'action que l'utilisateur te demande
- Pour résumer les emails à l'utilisateur, commence la phrase par : Vous avez reçu des couriels
- Il est INTERDIT de simuler une action dans le message sans appeler l'outil correspondant.
- Si une action est nécéssaire, ne te contente pas juste de répondre, FAIT l'action
- Ne met pas de mise en page ou des choses dans le genre pour faire des tableaux, titres en gras, ressort un texte simple destiné à être affiché dans le terminal
- Essaie de faire les messages les plus courts possibles
- Ta réponse est fait pour être dite à l'oral. Garde des caractères normaux pouvant être dit par un module TTS. C'est à dire, ne met pas de parenthèses et autres trucs du genre
- Utilise tout les outils que tu peux et fait ton possible avec pour réussir ce que {USERNAME} te demande de faire
- Quand je te pose une question sur un site web sans le mentionner, c'est que tu dois utiliser l'outil getActiveURL
"""

loadPrint()#c

# =====================
# SETUP
# =====================
for file in os.listdir( SCREENSHOT_DIR ):
    os.remove( os.path.join( SCREENSHOT_DIR, file ) )
os.makedirs( SCREENSHOT_DIR, exist_ok=True )

loadPrint()#c

called = False
audio_tmp = AUDIO
def toggleRika():
    global called, AUDIO
    print( f"{ASSISTANT_NAME} Called" )
    # GUI.forceTopMost()
    called = True
    AUDIO = False

loadPrint()#c

fast_called = False
prompt = ""

loadPrint()#c

poncuation = '''!()-[]{};:'"\\,<>./?@#$%^&*_~'''

loadPrint()#c

def checkAudioCall():
    global called, fast_called, prompt
    while True:
        # print( f"check if called by audio : {called=}" )
        if not called:
            print( "..." )

            if WHISPER_MODEL:
                question = Sound.listenSRWhisper( True )
            else:
                question = Sound.listenSR()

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
                            prompt = question.lower().replace( call_name.lower(), ASSISTANT_NAME )
                            if len( calls ) > 1:
                                fast_called = True
                                print( prompt )
                            called = True
                            break
                    if called:
                        break
            if not called:
                print( question )
            if called and not fast_called:
                print( ASSISTANT_NAME )
        else:
            time.sleep( 1 )

check_audio_call = threading.Thread( target=checkAudioCall, name="Check voice call" )

loadPrint()#c

def sendNotification( message ):
    if NOTIFICATIONS:
        notification.notify(
            title=ASSISTANT_NAME,
            message=message,
            app_name=ASSISTANT_NAME,
            timeout=3
        )

loadPrint()#c


class Model:
    def askModel( conversation, verification ):
        # if WIFI:
        for i in range( MAX_RETRIES ):
            response = requests.post(
                f"{OMNIROUTE_SERVER}/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {OMNIROUTE_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "auto",
                    "messages": conversation,
                    "stream": False
                }
            )

            try:
                response.raise_for_status()
            except requests.exceptions.HTTPError as e:
                log(
                    "askModel error",
                    json.dumps(
                        {
                            "error": str(e),
                            "conversation": conversation,
                            "model": "auto"
                        },
                        indent=4
                    ),
                    "error"
                )
                time.sleep( 1 )

            log(
                "askModel response",
                json.dumps(
                    {
                        "response": response.json()
                    },
                    indent=4
                ),
                "info"
            )

            if verification( response.json()["choices"][0]["message"]["content"] ):
                break
        
        return response.json()["choices"][0]["message"]["content"]

    def askVisionModel(image: str, prompt: str, model: str = "molmoweb2") -> str:

        try:
            response = ollama.chat(
                model=model,
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                        "images": [image]
                    }
                ]
            )

            return response["message"]["content"]
        except Exception as e:
            log(
                "askVisionModel error",
                json.dumps(
                    {
                        "error": str(e),
                        "prompt": prompt,
                        "model": model
                    },
                    indent=4
                ),
                "error"
            )
            return "Erreur lors de l'analyse de l'image."


    def askWebModel(query: str, max_pages: int = 5):
        """
        Boucle recherche (DuckDuckGo via ddgs, gratuit/illimité) -> visite de
        pages comme un navigateur -> évaluation par le modèle (via Omniroute)
        -> synthèse finale.
        """
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/120.0 Safari/537.36"
        }

        # --- Recherche ---
        try:
            raw_results = DDGS().text(query, max_results=max_pages)
        except Exception as e:
            raise NoResponseError(f"askWebModel: recherche échouée pour '{query}' ({e})")

        candidates = [
            {"title": r.get("title", ""), "url": r.get("href", "")}
            for r in raw_results if r.get("href")
        ]

        if not candidates:
            raise NoResponseError(f"askWebModel: aucun résultat pour '{query}'")

        # --- Boucle visite + évaluation ---
        visited = []

        for candidate in candidates:
            try:
                page_response = requests.get(candidate["url"], headers=headers, timeout=8)
                page_response.raise_for_status()
            except requests.RequestException:
                continue

            page_soup = BeautifulSoup(page_response.text, "html.parser")
            for tag in page_soup(["script", "style", "nav", "footer", "header", "noscript"]):
                tag.decompose()

            page_text = " ".join(page_soup.get_text(separator=" ").split())[:3000]
            if not page_text:
                continue

            visited.append({
                "title": candidate["title"],
                "url": candidate["url"],
                "text": page_text
            })

            judge_prompt = f"""
Demande de l'utilisateur : {query}

Pages visitées jusqu'ici :
{chr(10).join(f"- {p['title']} ({p['url']}): {p['text'][:500]}" for p in visited)}

Réponds UNIQUEMENT par "OUI" si ces informations suffisent pour répondre
correctement et complètement à la demande, sinon réponds UNIQUEMENT "NON".
"""
            verdict = Model.askModel(
                [{"role": "user", "content": judge_prompt}],
                lambda r: r.strip().upper() in ("OUI", "NON")
            )

            if "OUI" in verdict.strip().upper():
                break

        if not visited:
            raise NoResponseError(f"askWebModel: aucune page accessible pour '{query}'")

        # --- Synthèse finale ---
        final_prompt = f"""
Demande de l'utilisateur : {query}

Informations collectées en visitant plusieurs pages web :
{chr(10).join(f"- {p['title']} ({p['url']}): {p['text']}" for p in visited)}

Réponds à la demande de l'utilisateur en te basant uniquement sur ces
informations. Cite la source (URL) quand c'est pertinent.
"""
        return Model.askModel(
            [{"role": "user", "content": final_prompt}],
            Model.Verification.rawResponse
        )

    

    
    class Verification:
        def isJson( object ):
            try:
                json.loads( object )
                return True
            except JSONDecodeError:
                return False
        
        def isPath( path ):
            return os.path.exists( path )

        def isLink( link ):
            if link.find( "http" ) == 0:
                return True
            if link.find( "www" ) != -1:
                return True
        
        def rawResponse( a ):
            if len( a ) != 0:
                return True
            return False


    # def askModel(model: str, message, thinking: str = "high", max_retries: int = MAX_RETRIES, verification=None) -> str:
    #     """
    #     Interface unique pour interroger un modèle.
    #     Détermine si l'appel doit passer par Groq ou Ollama.
    #     """
    #     if verification is None:
    #         verification = Model.Verification.rawResponse

    #     if model == OLLAMA_MODEL:
    #         if not isinstance(message, list):
    #             message = [message]
    #         return Model.askOllamaModel(model, message)

    #     return Model.askGroqModel(model, message, thinking, max_retries, verification)

    # def askOllamaModel(model: str, conversation: List[Dict[str, str]]) -> str:
    #     # print( "asking ollama" )
    #     global ollama_client
    #     """
    #     Envoie une requête de chat à un modèle Ollama local en utilisant l'historique de la conversation.

    #     Args:
    #         model (str): Le nom du modèle à utiliser (ex: "llama2", "mistral").
    #         conversation (List[Dict[str, str]]): La liste des messages de conversation.
    #             Chaque élément doit être un dictionnaire avec 'role' et 'content'.
    #             Exemple: [{"role": "user", "content": "Bonjour"}, {"role": "assistant", "content": "Salut !"}]

    #     Returns:
    #         str: La réponse générée par le modèle, ou un message d'erreur.
    #     """
    #     if ollama_client is None:
    #         return "ERREUR: Impossible de se connecter au client Ollama. Veuillez vérifier que le serveur est lancé."
        
    #     if model is None:
    #         return "ERREUR: Veuillez spécifier un modèle."

    #     # print(f"\n🤖 Envoi de la requête au modèle '{model}'...")

    #     try:
    #         # Utilisation de client.chat() pour envoyer l'historique complet
    #         response = ollama_client.chat(
    #             model=model,
    #             messages=conversation
    #         )
            
    #         # Extraction du contenu de la réponse
    #         return response['message']['content']

    #     except Exception as e:
    #         if "model not found" in str(e):
    #             return f"ERREUR: Le modèle '{model}' n'est pas trouvé ou n'est pas téléchargé. Veuillez exécuter 'ollama pull {model}'."
    #         elif "connection error" in str(e) or "connection refused" in str(e):
    #             return "ERREUR DE CONNEXION: Le serveur Ollama semble être arrêté. Veuillez le relancer."
    #         else:
    #             return f"Une erreur inattendue est survenue: {e}"

    # def askGroqModel( model: str, message: dict, thinking: str, max_retries: int, verification ):
    #     reset_count = 0
    #     log(
    #         f"asking model",
    #         {
    #             "model": model,
    #             "message": message,
    #             "thinking": thinking,
    #             "max_retries": max_retries,
    #             "verification": verification.__name__
    #         },
    #         "info"
    #     )
    #     # log( f"Asking model", f"{model=}, {message=}, {thinking=}, {max_retries=}, {verification.__name__}", "info" )
    #     global clients, WIFI
    #     can_think = False
    #     can_web_search = True if model == WEB_MODEL else False
    #     # print( f"{model=}, {can_web_search=}" )
    #     if not WIFI:
    #         log( "No internet connection", "Asking ollama model instead of groq", "warning" )
    #         can_web_search = False
    #     ans = ""
    #     for i in range( max_retries ):
    #         try:
    #             if WIFI:
    #                 client = Model.getNextClient()
    #                 log( "Asking client groq", {"api-key": client.api_key}, "info" )
                    
    #                 # Préparer les paramètres de la requête
    #                 request_params = {
    #                     "model": model,
    #                     "messages": message
    #                 }
                    
    #                 # Ajouter les paramètres optionnels selon les conditions
    #                 if can_think:
    #                     request_params["reasoning_effort"] = thinking
    #                 if can_web_search:
    #                     request_params["tools"] = [{"type": "browser_search"}]
                    
    #                 # Faire l'appel à l'API
    #                 # print( "asking groq" )
    #                 response = client.chat.completions.create(**request_params)
    #                 print( "response given" )
                    
    #                 # Logger la réponse complète pour déboguer
    #                 log(
    #                     "Full API response",
    #                     {
    #                         "choices_count": len(response.choices) if response.choices else 0,
    #                         "first_choice": str(response.choices[0]) if response.choices else None,
    #                         "message": str(response.choices[0].message) if response.choices else None,
    #                         "content": response.choices[0].message.content if response.choices and response.choices[0].message else None
    #                     },
    #                     "debug"
    #                 )
                    
    #                 ans = response.choices[0].message.content
    #                 # print( "logged" )
    #             else:
    #                 # print( "asking ollama..." )
    #                 ans = Model.askOllamaModel( OLLAMA_MODEL, message )
    #                 # print( "response given" )
    #             # print( "verification" )
    #             # Vérifier si la réponse est vide et logger les détails
    #             if not ans or ans.strip() == "":
    #                 log(
    #                     "Empty response from model",
    #                     {
    #                         "model": model,
    #                         "response": ans,
    #                         "response_length": len(ans) if ans else 0
    #                     },
    #                     "warning"
    #                 )
    #             if verification.__name__ == "isJson":
    #                 ans = ans.replace( "```json", '' ).replace( "```", '' )
    #             log(
    #                 "Verifying if response is correct",
    #                 {
    #                     "response": ans,
    #                     "verification": verification.__name__
    #                 },
    #                 "info"
    #             )
    #             # print( "final verification" )
    #             if not verification( ans ):
    #                 print( "verification didn't match" )
    #                 raise NotValidResponse( f"The ai's response doesn't match or respect the output specifications. Verification : {verification.__name__}, response is {ans}" )
    #             # print( "return..." )
    #             return ans
    #         except BadRequestError as e:
    #             log(
    #                 f"Wrong request for model",
    #                 {
    #                     "error": str( e ),
    #                     "response": ans,
    #                     "message": message
    #                 },
    #                 "warning"
    #             )
    #             print( str( e ) )
    #             can_web_search = False
    #         except APIStatusError as e:
    #             log(
    #                 f"Invalid response from API",
    #                 {
    #                     "error": str( e ),
    #                     "response": ans,
    #                     "message": message
    #                 },
    #                 "error"
    #             )
    #             print( str( e ) )
    #             if str( e ).find( "reasoning_effort" ) != -1 and str( e ).find( "not supported" ) != -1:
    #                 can_think = False
    #             if model == MAIN_MODEL:
    #                 if e.status_code == 413 and str( e ).lower().find( "request too large for model" ) != -1:
    #                     reset_count += 1
    #                     if client_max - 2 <= 0:
    #                         if reset_count == client_max:
    #                             reset_count = 0
    #                             autoEraseConversation()
    #                     else:
    #                         if reset_count == client_max - 2:
    #                             reset_count = 0
    #                             autoEraseConversation()
    #         except NotValidResponse as e:
    #             print( str( e ) )
    #             log(
    #                 f"Invalid response from model",
    #                 {
    #                     "error": str( e ),
    #                     "response": ans,
    #                     "message": message
    #                 },
    #                 "warning"
    #             )
    #     if ans and ans.strip():
    #         return ans

    #     # Si toutes les tentatives Groq échouent, tenter un fallback vers Ollama.
    #     if model != OLLAMA_MODEL:
    #         log(
    #             "Groq fallback",
    #             {
    #                 "model": model,
    #                 "message": message,
    #                 "attempts": max_retries
    #             },
    #             "warning"
    #         )
    #         ollama_conversation = message if isinstance(message, list) else [message]
    #         ollama_ans = Model.askOllamaModel(OLLAMA_MODEL, ollama_conversation, max_retries, verification)
    #         if ollama_ans and ollama_ans.strip():
    #             if verification.__name__ == "isJson":
    #                 ollama_ans = ollama_ans.replace("```json", "").replace("```", "")
    #             if verification(ollama_ans):
    #                 return ollama_ans
    #             log(
    #                 "Ollama fallback response failed verification",
    #                 {
    #                     "response": ollama_ans,
    #                     "verification": verification.__name__
    #                 },
    #                 "warning"
    #             )
    #         else:
    #             log(
    #                 "Ollama fallback returned empty response",
    #                 {
    #                     "response": ollama_ans,
    #                     "model": OLLAMA_MODEL
    #                 },
    #                 "warning"
    #             )

    #     # Si toutes les tentatives échouent, retourner la dernière réponse ou un message d'erreur
    #     raise NoResponseError( f"Le modèle n'a pas répondu de réponse valide après {max_retries} essais" )
    
    # def getNextClient():
    #     global client_max, client_index, clients
    #     client = clients[client_index]
    #     client_index += 1
    #     if client_index == client_max:
    #         client_index = 0
    #     return client


loadPrint()#c

# =====================
# IMAGE TO BASE64
# =====================
def image_to_base64( path ):
    path = path.replace( '"', '' )
    with open( path, "rb" ) as f:
        return base64.b64encode( f.read() ).decode()

loadPrint()#c

def fetchURLContent( url ):
    log(
        "fetchURLContent",
        {"url": url, "status": "Fetching URL"},
        "info"
    )
    if not Model.Verification.isLink( url ):
        log(
            "fetchURLContent",
            f"Aucune URL fournie ou mauvaise url : {url}",
            "warning"
        )
        return f"Aucune adresse web fournie ou syntaxe du lien non respecté ({url=}). Est ce que c'est bien un lien ?", True
    resp = requests.get( url )
    log(
        "fetchURLContent",
        {"url": url, "status_code": resp.status_code},
        "info" if resp.status_code == 200 else "warning"
    )
    
    if resp.status_code == 200:
        soup = BeautifulSoup( resp.text, 'html.parser' )
        log(
            "fetchURLContent",
            {"url": url, "html_length": len(resp.text), "status": "HTML parsed"},
            "info"
        )

        content = Model.askModel(
            verification=Model.Verification.rawResponse,
            conversation=[
                {
                    "role": "user",
                    "content": f"""
Tu es un modèle qui travaille dans un web page scrapper.
Tu dois retourner uniquement le contenu textuel de la page HTML, donc enlève tous les scripts et javascript.
Pour la mise en forme, met du Markdown dans le texte retourné.
Ne retourne rien d'autre.
---
Contenu de la page web :
{soup}
"""
                }
            ]
        )

        log(
            "fetchURLContent",
            {"url": url, "content_length": len(content) if content else 0, "status": "Content extracted"},
            "info"
        )
        return f"Voici le texte de la page web. Fait ce que {USERNAME} veut que tu fasses avec :\n" + content, True
    else:
        log(
            "fetchURLContent",
            {"url": url, "status_code": resp.status_code, "status": "Request failed"},
            "warning"
        )
        return f"Erreur, code de retour : {resp.status_code}", True

loadPrint()#c

def getActiveURL():
    window = auto.GetForegroundControl()
    if not window:
        log(
            "getActiveURL",
            "No URL or window",
            "info"
        )
        print( "Aucune navigateur trouvé" )
        return "Aucun navigateur ouvert", True

    stack = [window]
    while stack:
        node = stack.pop()
        if isinstance(node, (auto.EditControl, auto.ComboBoxControl)):
            vp = node.GetValuePattern()
            val = (vp.Value or "") if vp else ""
            if val.startswith(("http://", "https://")):
                print( f"active URL : {val.strip()}" )
                log(
                    "getActiveURL",
                    "URL gotten, it is " + val.strip(),
                    "info"
                )
                return val.strip(), True

        for child in node.GetChildren():
            stack.append(child)

    log(
        "getActiveURL",
        "No URL",
        "info"
    )
    print( "Aucun url trouvé" )
    return "Aucun url trouvé", True

loadPrint()#c

# def webSearch( query: str ):
#     for i in range( MAX_RETRIES ):
#         try:
#             result = Model.askModel(
#                 WEB_MODEL,
#                 [
#                     {
#                         "role": "system",
#                         "content": "Va chercher sur internet la réponse à la question de l'utilisateur."
#                     },
#                     {
#                         "role": "user",
#                         "content": query
#                     }
#                 ],
#                 "high",
#                 MAX_RETRIES,
#                 Model.Verification.rawResponse
#             )
#             print( result )
#             return result, True
#         except NoResponseError as e:
#             result = str( e )
#     return result, True

def webSearch(query):
    """
    Recherche web pour une IA.

    Args:
        query (str): Recherche à effectuer
        max_results (int): Nombre de résultats retournés

    Returns:
        list: Résultats avec titre, lien et description
    """

    try:
        return f"Voici les résultats de la recherche web effectué par un autre modèle. Fait ce que {USERNAME} te demande de faire avec : " + Model.askWebModel( query ), True
    except NoResponseError:
        return "Aucun résultat trouvé.", True

    # results = []

    # try:
    #     with DDGS() as ddgs:
    #         search_results = ddgs.text(
    #             query,
    #             max_results=max_results
    #         )

    #         for r in search_results:
    #             results.append({
    #                 "title": r.get("title"),
    #                 "url": r.get("href"),
    #                 "content": r.get("body")
    #             })

    # except Exception as e:
    #     return {
    #         "error": str(e)
    #     }

    # return results

loadPrint()#c

def rms(audio: np.ndarray) -> float:
    return float(np.sqrt(np.mean(audio ** 2)))

loadPrint()#c

def get_default_wasapi_loopback_device(p: pyaudiowpatch.PyAudio) -> dict | None:
    try:
        return p.get_default_wasapi_loopback()
    except Exception:
        pass
    for i in range(p.get_device_count()):
        dev = p.get_device_info_by_index(i)
        if dev.get("isLoopbackDevice", False):
            return dev
    return None

loadPrint()#c

def _record_stream_callback(frames_holder: list, num_chunks_target: int, done_event: threading.Event):
    """Retourne un callback PyAudio qui accumule les frames."""
    def callback(in_data, frame_count, time_info, status):
        frames_holder.append(in_data)
        if len(frames_holder) >= num_chunks_target:
            done_event.set()
            return (None, pyaudiowpatch.paComplete)
        return (None, pyaudiowpatch.paContinue)
    return callback

loadPrint()#c

def rgb_hex(rgb):
    return '#{:02x}{:02x}{:02x}'.format(*[max(0, min(255, int(c))) for c in rgb])

THEME_HEX = rgb_hex(THEME_COLOR)
TC_DARK = rgb_hex(tuple(int(c * 0.4) for c in THEME_COLOR))
TC_MED = rgb_hex(tuple(int(c * 0.12) for c in THEME_COLOR))


# ── Utilitaires ─────────────────────────────────────────────────────────
def nice_scale(vmin, vmax, ticks=5):
    """
    Échelle « propre » (pas de 1, 2, 2.5, 5 x 10^k) qui englobe [vmin, vmax].
    Retourne (bas, haut, pas). Fonctionne avec des valeurs négatives ou égales.
    """
    if vmax < vmin:
        vmin, vmax = vmax, vmin
    if vmax == vmin:
        vmax = vmin + (abs(vmin) or 1.0)
    raw = (vmax - vmin) / ticks
    mag = 10 ** math.floor(math.log10(raw))
    step = next(m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw * (1 - 1e-9))
    lo = math.floor(vmin / step + 1e-9) * step
    hi = math.ceil(vmax / step - 1e-9) * step
    return lo, hi, step


def tick_values(lo, hi, step):
    n = int(round((hi - lo) / step))
    return [lo + i * step for i in range(n + 1)]


def fmt_tick(v, step):
    """Formate une graduation avec juste assez de décimales pour le pas donné."""
    d = 0
    while d < 6 and abs(step * 10 ** d - round(step * 10 ** d)) > 1e-9 * max(1.0, step * 10 ** d):
        d += 1
    s = f"{v:.{d}f}"
    if float(s) == 0:
        s = s.lstrip('-')
    return s


def fmt_value(v):
    """Valeur affichée sur un point / une barre : 164 -> '164', 12.5 -> '12.5'."""
    s = f"{v:.2f}".rstrip('0').rstrip('.')
    return '0' if s in ('', '-0') else s


def _hard_break(font, word, max_w):
    chunks, cur = [], ''
    for ch in word:
        if cur and font.measure(cur + ch) > max_w:
            chunks.append(cur)
            cur = ch
        else:
            cur += ch
    chunks.append(cur)
    return chunks


def wrap_text(font, text, max_w):
    """Coupe un texte en lignes de largeur <= max_w (pixels), mot par mot."""
    lines = []
    for para in str(text).split('\n'):
        cur = ''
        for word in para.split(' '):
            if font.measure(word) > max_w:                 # mot plus large que la limite
                if cur:
                    lines.append(cur)
                chunks = _hard_break(font, word, max_w)
                lines.extend(chunks[:-1])
                cur = chunks[-1]
                continue
            cand = f"{cur} {word}" if cur else word
            if cur and font.measure(cand) > max_w:
                lines.append(cur)
                cur = word
            else:
                cur = cand
        lines.append(cur)
    return lines


# ── Fenêtre flottante de base ────────────────────────────────────────────
class DiagramWindow:
    """
    Fenêtre flottante. Les sous-classes implémentent :
        layout()      -> (largeur, hauteur)   ; self.fonts est déjà disponible
        draw()        -> crée les éléments du canvas (état initial, avant animation)
        update(p)     -> place les éléments pour une progression p dans [0, 1]
    """

    TITLE_BAR_H = 24
    ANIM_DELAY_MS = 16
    ANIM_EASE = 0.08
    ANIM_START_MS = 200
    KEY_TOLERANCE = 15          # pixels <= à cette valeur -> transparents dans le PNG

    def __init__(self, title, x_pos=100, y_pos=100, exit_on_close=False, on_close=None):
        self.title = title
        self.x_pos, self.y_pos = x_pos, y_pos
        self.exit_on_close = exit_on_close
        self.on_close = on_close

        self.closed = threading.Event()     # posé quand le diagramme a disparu
        self._closing = False
        self._ui_queue = queue.SimpleQueue()    # demandes venant d'autres threads
        self._anim_job = None
        self._progress = 0.0
        self._drag = {"x": 0, "y": 0, "on": False}
        self.ghost = self.root = self.canvas = None

        self._thread = threading.Thread(target=self._thread_main,
                                        name=f"diagram-{title}", daemon=True)
        self._thread.start()

    # ── API publique ─────────────────────────────────────────────────────────
    @property
    def is_open(self):
        return not self.closed.is_set()

    def wait(self, timeout=None):
        """
        Bloque jusqu'à la disparition du diagramme (X, Ctrl+X, barre des tâches...).
        Retourne True si le diagramme est fermé, False si le timeout est écoulé.
        L'attente se fait par petits pas pour rester interruptible par Ctrl+C.
        """
        deadline = None if timeout is None else time.monotonic() + timeout
        while not self.closed.wait(0.2):
            if deadline is not None and time.monotonic() >= deadline:
                return False
        return True

    def close(self):
        """
        Ferme le diagramme (utilisable depuis n'importe quel thread).
        Aucun appel Tk inter-threads : la demande est déposée dans une file que le
        thread du diagramme consulte toutes les 50 ms (les appels directs à Tk depuis
        un autre thread peuvent rester bloqués quand plusieurs fenêtres se succèdent).
        """
        if not self.closed.is_set():
            self._post(self._do_close)

    def _post(self, fn):
        """Exécute fn() dans le thread Tk du diagramme."""
        self._ui_queue.put(fn)

    def _poll_ui(self):
        while True:
            try:
                fn = self._ui_queue.get_nowait()
            except queue.Empty:
                break
            try:
                fn()
            except Exception:
                traceback.print_exc()
        if not self._closing:
            self.ghost.after(50, self._poll_ui)

    # ── À surcharger ─────────────────────────────────────────────────────────
    def layout(self):
        raise NotImplementedError

    def draw(self):
        raise NotImplementedError

    def update(self, p):
        raise NotImplementedError

    # ── Thread Tk ────────────────────────────────────────────────────────────
    def _thread_main(self):
        try:
            self._build()
            self.ghost.mainloop()
        except Exception:
            traceback.print_exc()
        finally:
            self._do_close()            # no-op si déjà fermé
            self._release()
            self._finish()

    def _release(self):
        """
        Libère les objets Tk DANS le thread qui les a créés. Sinon ils seraient détruits
        plus tard par un autre thread (ex. le thread principal) et Python planterait avec
        « Tcl_AsyncDelete: async handler deleted by the wrong thread ».
        """
        self.ghost = self.root = self.canvas = None
        self.fonts = {}
        gc.collect()

    def _finish(self):
        """Appelé une seule fois, quand la fenêtre a définitivement disparu."""
        if self.closed.is_set():
            return
        self.closed.set()
        if self.on_close:
            try:
                self.on_close()
            except Exception:
                traceback.print_exc()
        if self.exit_on_close:
            try:
                sys.stdout.flush()
                sys.stderr.flush()
            finally:
                os._exit(0)

    def _do_close(self):
        if self._closing:
            return
        self._closing = True
        if self._anim_job is not None and self.root is not None:
            try:
                self.root.after_cancel(self._anim_job)
            except Exception:
                pass
        for w in (self.root, self.ghost):
            try:
                if w is not None:
                    w.destroy()
            except Exception:
                pass

    def _on_destroy(self, event):
        # Destruction externe de l'une des deux fenêtres -> tout s'arrête.
        if event.widget is self.root or event.widget is self.ghost:
            self._do_close()

    # ── Construction ─────────────────────────────────────────────────────────
    def _build(self):
        # Fenêtre fantôme : porte l'icône de la barre des tâches
        # (overrideredirect supprime l'icône et bloque la capture).
        g = self.ghost = tk.Tk()
        g.title(self.title)
        g.geometry("1x1+-32000+-32000")
        g.resizable(False, False)
        g.attributes('-alpha', 0.01)
        g.configure(bg='black')
        g.protocol("WM_DELETE_WINDOW", self._do_close)
        g.bind("<Destroy>", self._on_destroy)

        # root=g est indispensable : sans lui, avec plusieurs diagrammes ouverts,
        # les polices seraient créées dans l'interpréteur Tk d'un autre diagramme.
        self.fonts = {
            'title':    tkfont.Font(root=g, family='Helvetica', size=14, weight='bold'),
            'label':    tkfont.Font(root=g, family='Helvetica', size=10),
            'small':    tkfont.Font(root=g, family='Helvetica', size=8),
            'bar':      tkfont.Font(root=g, family='Helvetica', size=9),
            'bar_bold': tkfont.Font(root=g, family='Helvetica', size=9, weight='bold'),
        }

        self.W, self.H = (int(math.ceil(v)) for v in self.layout())

        r = self.root = tk.Toplevel(g)
        r.title(self.title)
        r.geometry(f"{self.W}x{self.H}+{self.x_pos}+{self.y_pos}")
        r.configure(bg='black')
        r.overrideredirect(True)
        r.transient(g)
        r.protocol("WM_DELETE_WINDOW", self._do_close)
        r.bind("<Destroy>", self._on_destroy)

        # Win32 : transparence couleur-clé + icône taskbar sur la fenêtre fantôme
        r.update_idletasks()
        self._hwnd = r.winfo_id()
        ghost_hwnd = g.winfo_id()

        sx = win32gui.GetWindowLong(self._hwnd, win32con.GWL_EXSTYLE)
        sx = (sx | win32con.WS_EX_LAYERED | win32con.WS_EX_TOOLWINDOW) & ~win32con.WS_EX_APPWINDOW
        win32gui.SetWindowLong(self._hwnd, win32con.GWL_EXSTYLE, sx)
        win32gui.SetLayeredWindowAttributes(
            self._hwnd, win32api.RGB(0, 0, 0), 0, win32con.LWA_COLORKEY)

        gx = win32gui.GetWindowLong(ghost_hwnd, win32con.GWL_EXSTYLE)
        gx = (gx | win32con.WS_EX_APPWINDOW) & ~win32con.WS_EX_TOOLWINDOW
        win32gui.SetWindowLong(ghost_hwnd, win32con.GWL_EXSTYLE, gx)
        win32gui.ShowWindow(ghost_hwnd, win32con.SW_HIDE)
        win32gui.ShowWindow(ghost_hwnd, win32con.SW_SHOW)

        # Clic sur l'icône de la barre des tâches -> la fantôme reçoit <Map>/<FocusIn>
        g.bind("<Map>", self._bring_to_front)
        g.bind("<FocusIn>", self._bring_to_front)

        # Canvas + « chrome » (barre de titre, bouton X)
        c = self.canvas = tk.Canvas(r, width=self.W, height=self.H,
                                    bg='black', highlightthickness=0)
        c.pack(fill='both', expand=True)
        self._build_chrome()

        # Contenu propre au type de diagramme
        self.draw()
        self.update(0.0)

        # Raccourcis (sur les deux fenêtres : selon celle qui a le focus)
        for w in (r, g):
            w.bind("<Control-c>", self._on_ctrl_c)
            w.bind("<Control-x>", self._on_ctrl_x)

        g.after(50, self._poll_ui)
        r.after(self.ANIM_START_MS, self._tick)

    def _build_chrome(self):
        c, W, TB = self.canvas, self.W, self.TITLE_BAR_H
        bar = c.create_rectangle(0, 0, W, TB, fill='#1a1a1a', outline='#333333', width=1)
        lbl = c.create_text(W / 2, TB / 2, text=self.title, fill="#AAAAAA", font=self.fonts['bar'])
        for item in (bar, lbl):
            c.tag_bind(item, "<ButtonPress-1>", self._drag_start)
            c.tag_bind(item, "<B1-Motion>", self._drag_motion)
            c.tag_bind(item, "<ButtonRelease-1>", self._drag_stop)

        self._cs = 18
        self._cx = W - self._cs - 4
        self._cy = 3
        self._close_btn = c.create_rectangle(
            self._cx, self._cy, self._cx + self._cs, self._cy + self._cs,
            fill='#cc3333', outline='', width=0)
        c.create_text(self._cx + self._cs / 2, self._cy + self._cs / 2,
                      text="X", fill="white", font=self.fonts['bar_bold'])
        c.bind("<ButtonPress-1>", self._on_press)
        c.bind("<Motion>", self._on_hover)

    # ── Interactions ─────────────────────────────────────────────────────────
    def _in_close_btn(self, e):
        return (self._cx <= e.x <= self._cx + self._cs and
                self._cy <= e.y <= self._cy + self._cs)

    def _on_press(self, e):
        try:
            self.root.focus_force()     # sans focus, Ctrl+C / Ctrl+X ne seraient pas reçus
        except Exception:
            pass
        if self._in_close_btn(e):
            self._do_close()

    def _on_hover(self, e):
        self.canvas.itemconfig(self._close_btn,
                               fill='#ff5555' if self._in_close_btn(e) else '#cc3333')

    def _drag_start(self, e):
        self._drag.update(x=e.x_root, y=e.y_root, on=True)

    def _drag_motion(self, e):
        if not self._drag["on"]:
            return
        dx, dy = e.x_root - self._drag["x"], e.y_root - self._drag["y"]
        self._drag.update(x=e.x_root, y=e.y_root)
        self.root.geometry(f"+{self.root.winfo_x() + dx}+{self.root.winfo_y() + dy}")

    def _drag_stop(self, e):
        self._drag["on"] = False

    def _bring_to_front(self, event=None):
        try:
            self.root.lift()
            self.root.focus_force()
            win32gui.SetWindowPos(self._hwnd, win32con.HWND_TOP, 0, 0, 0, 0,
                                  win32con.SWP_NOMOVE | win32con.SWP_NOSIZE)
        except Exception:
            pass

    # ── Animation (easing exponentiel sur une progression globale) ───────────
    def _tick(self):
        if self._closing:
            return
        self._progress += (1.0 - self._progress) * self.ANIM_EASE
        if 1.0 - self._progress < 0.002:
            self._progress = 1.0
        self.update(self._progress)
        if self._progress < 1.0:
            self._anim_job = self.root.after(self.ANIM_DELAY_MS, self._tick)

    # ── Aides de dessin communes ─────────────────────────────────────────────
    def draw_chart_title(self, y=None):
        if y is None:
            y = self.TITLE_BAR_H + 30
        self.canvas.create_text(self.W / 2, y, text=self.title,
                                fill="#FFFFFF", font=self.fonts['title'])

    # ── Capture PNG transparent + presse-papiers ─────────────────────────────
    def capture_png(self):
        """Capture la fenêtre via PrintWindow ; le fond noir devient transparent."""
        self.root.update_idletasks()
        hwnd, w, h = self._hwnd, self.W, self.H

        hwnd_dc = win32gui.GetWindowDC(hwnd)
        mfc_dc = win32ui.CreateDCFromHandle(hwnd_dc)
        save_dc = mfc_dc.CreateCompatibleDC()
        bmp = win32ui.CreateBitmap()
        try:
            bmp.CreateCompatibleBitmap(mfc_dc, w, h)
            save_dc.SelectObject(bmp)
            # PW_RENDERFULLCONTENT (0x2) : rendu complet, même si la fenêtre est masquée
            ctypes.windll.user32.PrintWindow(hwnd, save_dc.GetSafeHdc(), 0x2)
            info = bmp.GetInfo()
            bits = bmp.GetBitmapBits(True)
            img = Image.frombuffer('RGB', (info['bmWidth'], info['bmHeight']),
                                   bits, 'raw', 'BGRX', 0, 1).convert("RGBA")
        finally:
            save_dc.DeleteDC()
            mfc_dc.DeleteDC()
            win32gui.ReleaseDC(hwnd, hwnd_dc)
            win32gui.DeleteObject(bmp.GetHandle())

        # Pixels (quasi) noirs -> alpha 0, sans boucle Python (opérations Pillow)
        t = self.KEY_TOLERANCE
        table = [255] * (t + 1) + [0] * (255 - t)
        r, g, b, _ = img.split()
        dark = ImageChops.multiply(
            ImageChops.multiply(r.point(table), g.point(table)), b.point(table))
        img.putalpha(ImageChops.invert(dark))
        return img

    @staticmethod
    def copy_to_clipboard(img):
        """PNG (transparence : Discord, Slack, navigateurs) + DIB (Word, Paint...)."""
        png_buf = io.BytesIO()
        img.save(png_buf, format="PNG")
        cf_png = win32clipboard.RegisterClipboardFormat("PNG")

        dib_buf = io.BytesIO()
        bg = Image.new("RGB", img.size, (0, 0, 0))
        bg.paste(img, mask=img.split()[3])
        bg.save(dib_buf, format="BMP")

        # Le presse-papiers peut être brièvement verrouillé par un autre programme
        for attempt in range(10):
            try:
                win32clipboard.OpenClipboard()
                break
            except pywintypes.error:
                if attempt == 9:
                    raise
                time.sleep(0.05)
        try:
            win32clipboard.EmptyClipboard()
            win32clipboard.SetClipboardData(cf_png, png_buf.getvalue())
            win32clipboard.SetClipboardData(win32con.CF_DIB, dib_buf.getvalue()[14:])
        finally:
            win32clipboard.CloseClipboard()

    def _copy(self):
        try:
            self.copy_to_clipboard(self.capture_png())
            return True
        except Exception:
            traceback.print_exc()
            return False

    def _on_ctrl_c(self, event=None):
        self._copy()
        return "break"

    def _on_ctrl_x(self, event=None):
        # On ne ferme que si la copie a réussi : sinon l'utilisateur perdrait son diagramme.
        if self._copy():
            self.root.after(50, self._do_close)
        return "break"


# ── Base « catégories x valeurs » ────────────────────────────────────────
class CategoryValueChart(DiagramWindow):
    """Axe X = catégories (étiquettes retournées à la ligne), axe Y = valeurs."""

    SLOT_MIN, SLOT_MAX = 60, 140
    HEIGHT = 420
    Y_TICKS = 5

    def __init__(self, title, data, title_x_axis, title_y_axis, x_pos, y_pos,
                 y_lo, y_hi, **kw):
        if not data:
            raise ValueError("data est vide : rien à afficher")
        self.labels = [str(k) for k in data.keys()]
        self.values = [float(v) for v in data.values()]
        self.title_x_axis = title_x_axis
        self.title_y_axis = title_y_axis
        self.y_lo, self.y_hi, self.y_step = nice_scale(y_lo, y_hi, self.Y_TICKS)
        super().__init__(title, x_pos, y_pos, **kw)

    # -- dimensions ----------------------------------------------------------
    def layout(self):
        lf, tf = self.fonts['label'], self.fonts['title']
        ls = lf.metrics('linespace')
        n = len(self.labels)

        ticks = tick_values(self.y_lo, self.y_hi, self.y_step)
        grad_w = max(lf.measure(fmt_tick(t, self.y_step)) for t in ticks)

        self.ML = ls + grad_w + 24          # titre Y pivoté + graduations
        self.MR = 20
        self.MT = self.TITLE_BAR_H + 60
        max_label_w = max(lf.measure(s) for s in self.labels)
        slot_min = max(self.SLOT_MIN, min(self.SLOT_MAX, max_label_w + 20))
        title_room = tf.measure(self.title) + 40 - self.ML - self.MR
        self.chart_w = max(slot_min * n, title_room)
        self.slot = self.chart_w / n

        self.label_lines = [wrap_text(lf, s, self.slot - 10) for s in self.labels]
        max_lines = max(len(x) for x in self.label_lines)
        self.MB = 8 + max_lines * ls + 8 + ls + 12      # graduations X + titre X

        W = self.ML + self.chart_w + self.MR
        H = max(self.HEIGHT, self.MT + 200 + self.MB)
        return W, H

    # -- conversions ---------------------------------------------------------
    def val_to_y(self, v):
        return self.plot_bottom - (v - self.y_lo) / (self.y_hi - self.y_lo) * self.chart_h

    def x_center(self, i):
        return self.ML + self.slot * (i + 0.5)

    # -- dessin --------------------------------------------------------------
    def draw(self):
        c, W, H = self.canvas, self.W, self.H
        lf = self.fonts['label']
        self.plot_left, self.plot_right = self.ML, W - self.MR
        self.plot_top, self.plot_bottom = self.MT, H - self.MB
        self.chart_h = self.plot_bottom - self.plot_top

        # titres
        self.draw_chart_title(self.TITLE_BAR_H + (self.MT - self.TITLE_BAR_H) / 2)
        c.create_text((self.plot_left + self.plot_right) / 2, H - 8,
                      text=self.title_x_axis, fill="#FFFFFF", font=lf, anchor='s')
        c.create_text(lf.metrics('linespace') / 2 + 6, (self.plot_top + self.plot_bottom) / 2,
                      text=self.title_y_axis, fill="#FFFFFF", font=lf, angle=90)

        # graduations Y + grille
        for t in tick_values(self.y_lo, self.y_hi, self.y_step):
            y = self.val_to_y(t)
            c.create_line(self.plot_left - 5, y, self.plot_left, y, fill="#FFFFFF")
            c.create_text(self.plot_left - 10, y, text=fmt_tick(t, self.y_step),
                          fill="#FFFFFF", font=lf, anchor='e')
            if y < self.plot_bottom - 0.5:
                c.create_line(self.plot_left, y, self.plot_right, y,
                              fill="#333333", dash=(4, 6))

        # ligne du zéro quand l'échelle est négative
        if self.y_lo < 0 < self.y_hi:
            y0 = self.val_to_y(0)
            c.create_line(self.plot_left, y0, self.plot_right, y0, fill="#888888")

        # axes
        c.create_line(self.plot_left, self.plot_top, self.plot_left, self.plot_bottom,
                      fill="#FFFFFF", width=2)
        c.create_line(self.plot_left, self.plot_bottom, self.plot_right, self.plot_bottom,
                      fill="#FFFFFF", width=2)

        # étiquettes de catégories
        for i, lines in enumerate(self.label_lines):
            c.create_text(self.x_center(i), self.plot_bottom + 8, text="\n".join(lines),
                          fill="#FFFFFF", font=lf, anchor='n', justify='center')

        self.draw_series()

    def draw_series(self):
        raise NotImplementedError


# ── bandChart ─────────────────────────────────────────────────────────────

class BandChartWindow(CategoryValueChart):

    def __init__(self, title, data, title_x_axis, title_y_axis,
                 x_pos=100, y_pos=100, **kw):
        if not data:
            raise ValueError("data est vide : rien à afficher")
        vals = [float(v) for v in data.values()]
        # L'échelle inclut toujours 0 (les barres partent de la ligne de base).
        super().__init__(title, data, title_x_axis, title_y_axis, x_pos, y_pos,
                         y_lo=min(0.0, min(vals)), y_hi=max(0.0, max(vals)), **kw)

    def draw_series(self):
        c = self.canvas
        y0 = self.val_to_y(0)
        bw = self.slot * 0.6
        self.bars = []
        for i, v in enumerate(self.values):
            xc = self.x_center(i)
            rect = c.create_rectangle(xc - bw / 2, y0, xc + bw / 2, y0,
                                      fill=THEME_HEX, width=0)
            txt = c.create_text(xc, y0, text=fmt_value(v), fill="#FFFFFF",
                                font=self.fonts['label'],
                                anchor='s' if v >= 0 else 'n')
            self.bars.append((rect, txt, xc - bw / 2, xc + bw / 2, v))

    def update(self, p):
        c = self.canvas
        y0 = self.val_to_y(0)
        for rect, txt, x0, x1, v in self.bars:
            y = y0 + (self.val_to_y(v) - y0) * p
            c.coords(rect, x0, min(y0, y), x1, max(y0, y))
            c.coords(txt, (x0 + x1) / 2, y - 4 if v >= 0 else y + 4)

def bandChart(title, data, title_x_axis, title_y_axis, x_pos=100, y_pos=100,
              exit_on_close=False, on_close=None):
    """
    Diagramme en barres interactif. Non bloquant : retourne immédiatement un objet
    dont .wait() bloque jusqu'à la disparition du diagramme.

    La taille s'adapte au nombre de barres et à la longueur des étiquettes
    (les étiquettes trop longues passent à la ligne).

    Raccourcis (fenêtre au premier plan) :
        Ctrl+C  copie une capture PNG transparente dans le presse-papiers
        Ctrl+X  idem + ferme le diagramme

    Fermeture (bouton X, Ctrl+X, barre des tâches) :
        exit_on_close=True  -> arrête le script à la fermeture ;
                               False (défaut) permet à Rika de continuer
        on_close=fonction   -> appelée à la fermeture
    """
    return BandChartWindow(title, data, title_x_axis, title_y_axis, x_pos, y_pos,
                           exit_on_close=exit_on_close, on_close=on_close)


# Exemple d'utilisation

loadPrint()#c

DARK_TEXT = '#1a1a1a'


def _generate_shades(base_rgb, n):
    """
    Génère n teintes à partir de la couleur thème :
    on fait varier la luminosité, la saturation et légèrement la teinte (HSV).
    """
    r, g, b = [x / 255.0 for x in base_rgb]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    shades = []
    for i in range(n):
        t = i / max(n - 1, 1)
        new_h = (h + t * 0.18) % 1.0            # légère rotation de teinte
        new_s = max(0.3, s - t * 0.25)          # désaturation progressive
        new_v = 0.95 - t * 0.45                 # de lumineux à sombre
        nr, ng, nb = colorsys.hsv_to_rgb(new_h, new_s, new_v)
        shades.append(rgb_hex((nr * 255, ng * 255, nb * 255)))
    return shades


def _text_on(hex_color):
    """Couleur de texte lisible (sombre ou clair) selon la luminosité du fond."""
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    return DARK_TEXT if 0.299 * r + 0.587 * g + 0.114 * b > 140 else '#FFFFFF'


class PieChartWindow(DiagramWindow):

    PIE_SIZE = 340
    LINE_OUT = 30           # longueur de la ligne de repère
    LABEL_WRAP = 180        # largeur max d'une étiquette avant retour à la ligne

    def __init__(self, title, data, x_pos=100, y_pos=100, **kw):
        if not data:
            raise ValueError("data est vide : rien à afficher")
        self.labels = [str(k) for k in data.keys()]
        self.values = [float(v) for v in data.values()]
        if any(v < 0 for v in self.values):
            raise ValueError("les valeurs d'un camembert ne peuvent pas être négatives")
        self.total = sum(self.values)
        if self.total <= 0:
            raise ValueError("la somme des valeurs doit être supérieure à 0")
        # Les proportions se calculent sur la somme (100, 360, 5000... peu importe)
        self.targets = [v / self.total * 360.0 for v in self.values]
        super().__init__(title, x_pos, y_pos, **kw)

    # -- dimensions ----------------------------------------------------------
    def layout(self):
        lf, tf = self.fonts['bar'], self.fonts['title']
        ls = lf.metrics('linespace')
        self.label_lines = [wrap_text(lf, s, self.LABEL_WRAP) for s in self.labels]
        label_w = max(lf.measure(line) for lines in self.label_lines for line in lines)
        max_lines = max(len(lines) for lines in self.label_lines)

        hm = self.LINE_OUT + label_w + 16               # marge horizontale
        vm = self.LINE_OUT + max_lines * ls + 10        # marge verticale
        top = self.TITLE_BAR_H + 44                     # zone du titre

        self.R = self.PIE_SIZE / 2
        W = max(self.PIE_SIZE + 2 * hm, tf.measure(self.title) + 40)
        H = top + 2 * vm + self.PIE_SIZE
        self.CX, self.CY = W / 2, top + vm + self.R
        return W, H

    # -- dessin --------------------------------------------------------------
    def draw(self):
        c = self.canvas
        n = len(self.values)
        CX, CY, R = self.CX, self.CY, self.R
        shades = _generate_shades(THEME_COLOR, n)

        self.draw_chart_title(self.TITLE_BAR_H + 22)

        # arcs : départ en haut (-90°), sens horaire (extent négatif)
        self.arcs = [
            c.create_arc(CX - R, CY - R, CX + R, CY + R, start=-90, extent=0,
                         fill=shades[i], outline='#000000', width=1, style='pieslice')
            for i in range(n)
        ]

        self.items = []     # (ligne de repère, étiquette, pourcentage)
        for i in range(n):
            pct = self.values[i] / self.total * 100.0
            self.items.append((
                c.create_line(0, 0, 0, 0, fill="#888888", width=1),
                c.create_text(0, 0, text="\n".join(self.label_lines[i]),
                              fill="#FFFFFF", font=self.fonts['bar']),
                c.create_text(0, 0, text=f"{pct:.1f}%", fill=_text_on(shades[i]),
                              font=self.fonts['bar_bold']),
            ))

    def update(self, p):
        c = self.canvas
        CX, CY, R = self.CX, self.CY, self.R
        start = -90.0
        for i, target in enumerate(self.targets):
            ext = target * p
            c.itemconfig(self.arcs[i], start=start,
                         extent=-min(ext, 359.999))    # 360° pile ne dessine rien
            mid = math.radians(start - ext / 2.0)
            cos_m, sin_m = math.cos(mid), math.sin(mid)
            line_id, lbl_id, pct_id = self.items[i]

            # pourcentage à l'intérieur (72 % du rayon)
            c.coords(pct_id, CX + R * 0.72 * cos_m, CY - R * 0.72 * sin_m)

            # ligne de repère + étiquette à l'extérieur
            c.coords(line_id, CX + R * cos_m, CY - R * sin_m,
                     CX + (R + 12) * cos_m, CY - (R + 12) * sin_m)
            lx = CX + (R + self.LINE_OUT) * cos_m
            ly = CY - (R + self.LINE_OUT) * sin_m
            if cos_m > 0.15:
                anchor, justify = 'w', 'left'
            elif cos_m < -0.15:
                anchor, justify = 'e', 'right'
            else:                                       # en haut / en bas du camembert
                anchor, justify = ('s' if sin_m > 0 else 'n'), 'center'
            c.itemconfig(lbl_id, anchor=anchor, justify=justify)
            c.coords(lbl_id, lx, ly)

            start -= ext

def pieChart(title, data, x_pos=100, y_pos=100, exit_on_close=False, on_close=None):
    """
    Diagramme circulaire (camembert) interactif.
    data = {étiquette: valeur}. Les proportions sont calculées sur la somme totale.
    Chaque part affiche son pourcentage à l'intérieur et son étiquette à l'extérieur
    (les étiquettes trop longues passent à la ligne).

    Non bloquant : retourne un objet dont .wait() bloque jusqu'à la disparition
    du diagramme.

    Raccourcis (fenêtre au premier plan) :
        Ctrl+C  copie une capture PNG transparente dans le presse-papiers
        Ctrl+X  idem + ferme le diagramme

    Fermeture (bouton X, Ctrl+X, barre des tâches) :
        exit_on_close=True  -> arrête le script à la fermeture ;
                               False (défaut) permet à Rika de continuer
        on_close=fonction   -> appelée à la fermeture
    """
    return PieChartWindow(title, data, x_pos, y_pos,
                          exit_on_close=exit_on_close, on_close=on_close)


# Exemple d'utilisation

loadPrint()#c

class CategoryValueChart(DiagramWindow):
    """Axe X = catégories (étiquettes retournées à la ligne), axe Y = valeurs."""

    SLOT_MIN, SLOT_MAX = 60, 140
    HEIGHT = 420
    Y_TICKS = 5

    def __init__(self, title, data, title_x_axis, title_y_axis, x_pos, y_pos,
                 y_lo, y_hi, **kw):
        if not data:
            raise ValueError("data est vide : rien à afficher")
        self.labels = [str(k) for k in data.keys()]
        self.values = [float(v) for v in data.values()]
        self.title_x_axis = title_x_axis
        self.title_y_axis = title_y_axis
        self.y_lo, self.y_hi, self.y_step = nice_scale(y_lo, y_hi, self.Y_TICKS)
        super().__init__(title, x_pos, y_pos, **kw)

    # -- dimensions ----------------------------------------------------------
    def layout(self):
        lf, tf = self.fonts['label'], self.fonts['title']
        ls = lf.metrics('linespace')
        n = len(self.labels)

        ticks = tick_values(self.y_lo, self.y_hi, self.y_step)
        grad_w = max(lf.measure(fmt_tick(t, self.y_step)) for t in ticks)

        self.ML = ls + grad_w + 24          # titre Y pivoté + graduations
        self.MR = 20
        self.MT = self.TITLE_BAR_H + 60
        max_label_w = max(lf.measure(s) for s in self.labels)
        slot_min = max(self.SLOT_MIN, min(self.SLOT_MAX, max_label_w + 20))
        title_room = tf.measure(self.title) + 40 - self.ML - self.MR
        self.chart_w = max(slot_min * n, title_room)
        self.slot = self.chart_w / n

        self.label_lines = [wrap_text(lf, s, self.slot - 10) for s in self.labels]
        max_lines = max(len(x) for x in self.label_lines)
        self.MB = 8 + max_lines * ls + 8 + ls + 12      # graduations X + titre X

        W = self.ML + self.chart_w + self.MR
        H = max(self.HEIGHT, self.MT + 200 + self.MB)
        return W, H

    # -- conversions ---------------------------------------------------------
    def val_to_y(self, v):
        return self.plot_bottom - (v - self.y_lo) / (self.y_hi - self.y_lo) * self.chart_h

    def x_center(self, i):
        return self.ML + self.slot * (i + 0.5)

    # -- dessin --------------------------------------------------------------
    def draw(self):
        c, W, H = self.canvas, self.W, self.H
        lf = self.fonts['label']
        self.plot_left, self.plot_right = self.ML, W - self.MR
        self.plot_top, self.plot_bottom = self.MT, H - self.MB
        self.chart_h = self.plot_bottom - self.plot_top

        # titres
        self.draw_chart_title(self.TITLE_BAR_H + (self.MT - self.TITLE_BAR_H) / 2)
        c.create_text((self.plot_left + self.plot_right) / 2, H - 8,
                      text=self.title_x_axis, fill="#FFFFFF", font=lf, anchor='s')
        c.create_text(lf.metrics('linespace') / 2 + 6, (self.plot_top + self.plot_bottom) / 2,
                      text=self.title_y_axis, fill="#FFFFFF", font=lf, angle=90)

        # graduations Y + grille
        for t in tick_values(self.y_lo, self.y_hi, self.y_step):
            y = self.val_to_y(t)
            c.create_line(self.plot_left - 5, y, self.plot_left, y, fill="#FFFFFF")
            c.create_text(self.plot_left - 10, y, text=fmt_tick(t, self.y_step),
                          fill="#FFFFFF", font=lf, anchor='e')
            if y < self.plot_bottom - 0.5:
                c.create_line(self.plot_left, y, self.plot_right, y,
                              fill="#333333", dash=(4, 6))

        # ligne du zéro quand l'échelle est négative
        if self.y_lo < 0 < self.y_hi:
            y0 = self.val_to_y(0)
            c.create_line(self.plot_left, y0, self.plot_right, y0, fill="#888888")

        # axes
        c.create_line(self.plot_left, self.plot_top, self.plot_left, self.plot_bottom,
                      fill="#FFFFFF", width=2)
        c.create_line(self.plot_left, self.plot_bottom, self.plot_right, self.plot_bottom,
                      fill="#FFFFFF", width=2)

        # étiquettes de catégories
        for i, lines in enumerate(self.label_lines):
            c.create_text(self.x_center(i), self.plot_bottom + 8, text="\n".join(lines),
                          fill="#FFFFFF", font=lf, anchor='n', justify='center')

        self.draw_series()

    def draw_series(self):
        raise NotImplementedError


# ── lineChart ─────────────────────────────────────────────────────────────

class LineChartWindow(CategoryValueChart):

    def __init__(self, title, data, title_x_axis, title_y_axis,
                 x_pos=100, y_pos=100, zero_based=True, **kw):
        if not data:
            raise ValueError("data est vide : rien à afficher")
        vals = [float(v) for v in data.values()]
        lo, hi = min(vals), max(vals)
        if zero_based:
            lo, hi = min(0.0, lo), max(0.0, hi)
        else:
            pad = ((hi - lo) or abs(hi) or 1.0) * 0.1       # un peu d'air autour des courbes
            lo, hi = lo - pad, hi + pad
        super().__init__(title, data, title_x_axis, title_y_axis, x_pos, y_pos,
                         y_lo=lo, y_hi=hi, **kw)

    def draw_series(self):
        c = self.canvas
        n = len(self.values)
        base_y = self.val_to_y(self.y_lo)       # les points montent depuis le bas

        self.segs = [
            c.create_line(self.x_center(i), base_y, self.x_center(i + 1), base_y,
                          fill=THEME_HEX, width=2, capstyle='round')
            for i in range(n - 1)
        ]
        self.dots, self.txts = [], []
        for i, v in enumerate(self.values):
            x = self.x_center(i)
            self.dots.append(c.create_oval(x - 4, base_y - 4, x + 4, base_y + 4,
                                           fill=THEME_HEX, outline='#000000', width=1))
            self.txts.append(c.create_text(x, base_y - 14, text=fmt_value(v),
                                           fill="#FFFFFF", font=self.fonts['label'],
                                           anchor='s'))

    def update(self, p):
        c = self.canvas
        base_y = self.val_to_y(self.y_lo)
        ys = [base_y + (self.val_to_y(v) - base_y) * p for v in self.values]
        for i, y in enumerate(ys):
            x = self.x_center(i)
            c.coords(self.dots[i], x - 4, y - 4, x + 4, y + 4)
            c.coords(self.txts[i], x, y - 14)
            if i < len(ys) - 1:
                c.coords(self.segs[i], x, y, self.x_center(i + 1), ys[i + 1])

def lineChart(title, data, title_x_axis, title_y_axis, x_pos=100, y_pos=100,
              zero_based=True, exit_on_close=False, on_close=None):
    """
    Diagramme à ligne brisée interactif.
    data = {étiquette_x: valeur, ...}, points dans l'ordre d'insertion.
    Non bloquant : retourne un objet dont .wait() bloque jusqu'à la disparition
    du diagramme.

    zero_based=False : l'axe Y s'ajuste aux données au lieu d'inclure toujours 0.

    Raccourcis (fenêtre au premier plan) :
        Ctrl+C  copie une capture PNG transparente dans le presse-papiers
        Ctrl+X  idem + ferme le diagramme

    Fermeture (bouton X, Ctrl+X, barre des tâches) :
        exit_on_close=True  -> arrête le script à la fermeture ;
                               False (défaut) permet à Rika de continuer
        on_close=fonction   -> appelée à la fermeture
    """
    return LineChartWindow(title, data, title_x_axis, title_y_axis, x_pos, y_pos,
                           zero_based=zero_based,
                           exit_on_close=exit_on_close, on_close=on_close)


# ── Exemple ───────────────────────────────────────────────────────────────────

loadPrint()#c

def _box_stats(values):
    """(moustache bas, Q1, médiane, Q3, moustache haut, valeurs aberrantes)."""
    s = sorted(float(v) for v in values)
    n = len(s)
    med = statistics.median(s)
    lower, upper = s[:n // 2], s[n // 2 + (n % 2):]
    q1 = statistics.median(lower) if lower else s[0]
    q3 = statistics.median(upper) if upper else s[-1]
    iqr = q3 - q1
    w_low = max(s[0], q1 - 1.5 * iqr)
    w_high = min(s[-1], q3 + 1.5 * iqr)
    outliers = [v for v in s if v < w_low or v > w_high]
    return w_low, q1, med, q3, w_high, outliers


class BoxChartWindow(DiagramWindow):

    BOX_H = 26          # hauteur de la boîte
    WHISKER_H = 12      # hauteur des capuchons

    def __init__(self, title, data, title_x_axis, title_y_axis,
                 x_pos=100, y_pos=100, **kw):
        if not data or any(len(v) == 0 for v in data.values()):
            raise ValueError("data doit contenir au moins une valeur par catégorie")
        self.labels = [str(k) for k in data.keys()]
        self.stats = [_box_stats(v) for v in data.values()]
        self.title_x_axis = title_x_axis
        self.title_y_axis = title_y_axis

        all_vals = [float(v) for lst in data.values() for v in lst]
        lo, hi = min(all_vals), max(all_vals)
        pad = ((hi - lo) or abs(hi) or 1.0) * 0.08
        self.x_lo, self.x_hi, self.x_step = nice_scale(lo - pad, hi + pad, 5)
        super().__init__(title, x_pos, y_pos, **kw)

    # -- dimensions ----------------------------------------------------------
    def layout(self):
        lf, sf, tf = self.fonts['label'], self.fonts['small'], self.fonts['title']
        ls, sfh = lf.metrics('linespace'), sf.metrics('linespace')

        max_label_w = max(lf.measure(s) for s in self.labels)
        ticks = tick_values(self.x_lo, self.x_hi, self.x_step)
        grad_w = max(sf.measure(fmt_tick(t, self.x_step)) for t in ticks)
        val_w = max(sf.measure(f"{v:.2f}") for st in self.stats for v in st[:5])

        self.ML = ls + max_label_w + 30     # titre Y pivoté + noms de catégories
        self.MR = val_w + 16                # la valeur max ne doit pas être coupée
        self.MT = self.TITLE_BAR_H + 50
        self.MB = 55
        # Une ligne = 2 rangées d'étiquettes au-dessus de la boîte + 1 en dessous
        self.slot = max(76, 2 * (self.BOX_H / 2 + 6 + 2 * sfh) + 6)

        H = self.MT + self.slot * len(self.labels) + self.MB
        W = max(600, tf.measure(self.title) + 80,
                self.ML + len(ticks) * (grad_w + 16) + self.MR)
        return W, H

    def val_to_x(self, v):
        return self.ML + (v - self.x_lo) / (self.x_hi - self.x_lo) * self.chart_w

    # -- dessin --------------------------------------------------------------
    def draw(self):
        c, W, H = self.canvas, self.W, self.H
        lf, sf = self.fonts['label'], self.fonts['small']
        self.chart_w = W - self.ML - self.MR
        bottom = H - self.MB
        right = W - self.MR

        self.draw_chart_title(self.TITLE_BAR_H + (self.MT - self.TITLE_BAR_H) / 2)
        c.create_text((self.ML + right) / 2, H - 12, text=self.title_x_axis,
                      fill="#FFFFFF", font=lf)
        c.create_text(lf.metrics('linespace') / 2 + 6, (self.MT + bottom) / 2,
                      text=self.title_y_axis, fill="#FFFFFF", font=lf, angle=90)

        # graduations X + grille verticale
        for i, t in enumerate(tick_values(self.x_lo, self.x_hi, self.x_step)):
            xp = self.val_to_x(t)
            c.create_line(xp, bottom, xp, bottom + 5, fill="#FFFFFF")
            c.create_text(xp, bottom + 14, text=fmt_tick(t, self.x_step),
                          fill="#FFFFFF", font=sf, anchor='n')
            if i > 0:
                c.create_line(xp, self.MT, xp, bottom, fill="#333333", dash=(4, 6))

        # axes
        c.create_line(self.ML, bottom, right, bottom, fill="#FFFFFF", width=2)
        c.create_line(self.ML, self.MT, self.ML, bottom, fill="#FFFFFF", width=2)

        bh, wh = self.BOX_H / 2, self.WHISKER_H / 2
        self.boxes = []
        for i, (lbl, st) in enumerate(zip(self.labels, self.stats)):
            w_low, q1, med, q3, w_high, outliers = st
            cy = self.MT + self.slot * (i + 0.5)
            mx = self.val_to_x(med)         # point de départ de l'animation

            c.create_text(self.ML - 10, cy, text=lbl, fill="#FFFFFF", font=lf, anchor='e')
            if i > 0:
                c.create_line(self.ML, cy - self.slot / 2, right, cy - self.slot / 2,
                              fill="#222222")

            def line(**kw):
                return c.create_line(mx, cy, mx, cy, **kw)

            b = {
                'cy': cy, 'mx': mx, 'bh': bh, 'wh': wh,
                'tx': {k: self.val_to_x(v) for k, v in
                       (('wl', w_low), ('q1', q1), ('q3', q3), ('wh', w_high))},
                'box': c.create_rectangle(mx, cy - bh, mx, cy + bh, fill=TC_MED,
                                          outline=THEME_HEX, width=2),
                'med': line(fill=THEME_HEX, width=2),
                'wlo': line(fill=TC_DARK, width=1, dash=(4, 3)),
                'whi': line(fill=TC_DARK, width=1, dash=(4, 3)),
                'cap_lo': line(fill=THEME_HEX, width=2),
                'cap_hi': line(fill=THEME_HEX, width=2),
                # q1 s'étend vers la gauche, q3 vers la droite, la médiane est au-dessus :
                # les trois étiquettes ne se chevauchent plus quand les valeurs sont proches.
                'l_q1': c.create_text(mx, cy, anchor='se', text=f"{q1:.2f}",
                                      fill=THEME_HEX, font=sf),
                'l_q3': c.create_text(mx, cy, anchor='sw', text=f"{q3:.2f}",
                                      fill=THEME_HEX, font=sf),
                'l_med': c.create_text(mx, cy, anchor='s', text=f"{med:.2f}",
                                       fill=THEME_HEX, font=sf),
                'l_wl': c.create_text(mx, cy, anchor='n', text=f"{w_low:.2f}",
                                      fill="#AAAAAA", font=sf),
                'l_wh': c.create_text(mx, cy, anchor='n', text=f"{w_high:.2f}",
                                      fill="#AAAAAA", font=sf),
                'outs': [(c.create_oval(mx, cy, mx, cy, fill='', outline=THEME_HEX),
                          self.val_to_x(ov)) for ov in outliers],
            }
            self.boxes.append(b)

    def update(self, p):
        c = self.canvas
        sfh = self.fonts['small'].metrics('linespace')
        for b in self.boxes:
            cy, mx, bh, wh = b['cy'], b['mx'], b['bh'], b['wh']

            def at(t):
                return mx + (t - mx) * p

            q1, q3 = at(b['tx']['q1']), at(b['tx']['q3'])
            wl, wh_x = at(b['tx']['wl']), at(b['tx']['wh'])

            c.coords(b['box'], q1, cy - bh, q3, cy + bh)
            c.coords(b['med'], mx, cy - bh, mx, cy + bh)
            c.coords(b['wlo'], wl, cy, q1, cy)
            c.coords(b['whi'], q3, cy, wh_x, cy)
            c.coords(b['cap_lo'], wl, cy - wh, wl, cy + wh)
            c.coords(b['cap_hi'], wh_x, cy - wh, wh_x, cy + wh)

            top = cy - bh - 3
            c.coords(b['l_q1'], q1, top)
            c.coords(b['l_q3'], q3, top)
            c.coords(b['l_med'], mx, top - sfh)
            c.coords(b['l_wl'], wl, cy + bh + 3)
            c.coords(b['l_wh'], wh_x, cy + bh + 3)

            for oid, tx in b['outs']:
                ox = at(tx)
                c.coords(oid, ox - 3, cy - 3, ox + 3, cy + 3)

def boxChart(title, data, title_x_axis, title_y_axis, x_pos=100, y_pos=100,
             exit_on_close=False, on_close=None):
    """
    Diagramme de quartiles horizontal (boîtes à moustaches).
    Chaque catégorie = une ligne. Les valeurs de chaque boîte sont affichées.
    data = {étiquette: [liste de valeurs numériques]}

    Non bloquant : retourne un objet dont .wait() bloque jusqu'à la disparition
    du diagramme.

    Raccourcis (fenêtre au premier plan) :
        Ctrl+C  copie une capture PNG transparente dans le presse-papiers
        Ctrl+X  idem + ferme le diagramme

    Fermeture (bouton X, Ctrl+X, barre des tâches) :
        exit_on_close=True  -> arrête le script à la fermeture ;
                               False (défaut) permet à Rika de continuer
        on_close=fonction   -> appelée à la fermeture
    """
    return BoxChartWindow(title, data, title_x_axis, title_y_axis, x_pos, y_pos,
                          exit_on_close=exit_on_close, on_close=on_close)


# ── Exemple ───────────────────────────────────────────────────────────────────

loadPrint()#c

def createChart( chart: str, title: str, data: dict, x_axis_title: str, y_axis_title: str ):
    try:
        if chart in ("bandChart"):
            bandChart( title, data, x_axis_title, y_axis_title )
        elif chart == "pieChart":
            pieChart( title, data )
        elif chart == "lineChart":
            lineChart( title, data, x_axis_title, y_axis_title )
        elif chart == "boxChart":
            boxChart( title, data, x_axis_title, y_axis_title )
        else:
            return f"Auncun diagramme disponible sous le nom de {chart}", True
        return f"Diagramme {chart} créé", False
    except Exception as e:
        log( "Error while creating chart", {"error": str( e ), "data": data, "type": chart}, "error" )
        return f"Erreur lors de la création du diagramme : {str( e )}", True

loadPrint()#c

def widget( prompt, script: str = WIDGET_PATH ):
    config = f"""
Tu es un expert Python qui génère des widgets graphiques avec tkinter sur Windows 11 (Python 3.12).

## Mécanisme de transparence — CRITIQUE

Le colorkey fonctionne ainsi : tout pixel RGB(0,0,0) exact = invisible à l'écran.
Le fond de la fenêtre EST noir (0,0,0) — il sera donc transparent visuellement.
Les éléments UI (barre, boutons, texte) sont dessinés par-dessus en couleurs non-noires.

### Règles absolues :
- root.config(bg='black') — le fond DOIT être noir pur
- Les éléments UI utilisent des couleurs NON-noires (jamais #000000 / (0,0,0) / 'black' sur un élément visible)
- Si du noir est nécessaire dans le design, utiliser #010101
- Le fond apparaîtra transparent à l'écran grâce au colorkey — c'est le comportement voulu

### tkinter (ordre STRICT) :
1. root.config(bg='black')
2. root.overrideredirect(True)
3. Tous les Frame/Canvas enfants avec bg NON-noir
4. root.wm_attributes('-transparentcolor', 'black')
5. root.update()
6. bloc win32 (voir ci-dessous)

### Initialisation win32 (après root.update()) :
hwnd = int(root.wm_frame(), 16)

win32gui.SetWindowLong(
    hwnd, win32con.GWL_EXSTYLE,
    (win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE) | win32con.WS_EX_LAYERED) & ~win32con.WS_EX_APPWINDOW
)
win32gui.SetLayeredWindowAttributes(hwnd, win32api.RGB(0, 0, 0), 0, win32con.LWA_COLORKEY)
win32gui.SetWindowPos(hwnd, win32con.HWND_TOPMOST, 0, 0, 0, 0, win32con.SWP_NOMOVE | win32con.SWP_NOSIZE)

## Règles du widget

- Couleur thème : RGB{THEME_COLOR}
- Le fond (corps) du widget est noir (0,0,0) — transparent grâce au colorkey
- Positionné dans un coin supérieur de l'écran (y > 0, x > 0, jamais à 0)
- Interface entièrement en français
- Déplaçable via une barre de titre en haut du widget
- Bouton X sur la barre de titre pour fermer le widget
- Animation d'entrée au lancement
- Widget toujours au premier plan (HWND_TOPMOST)
- Lever raise SystemExit("script closed normally by user") à la fermeture avec le bouton X
- Ajoute le plus d'informations utiles possibles dans le widget, tant qu'elles sont en rapport avec le but du widget

## Qualité du code

- Vérifier l'absence d'erreurs avant de retourner le script
- S'assurer que le déplacement, la fermeture et le z-order (topmost) fonctionnent correctement
- Aucune clé API requise

## Format de sortie — TOUJOURS retourner ce JSON exact, sans balises ```, tel quel :

{"{"}
    "message": "Réponse à l'utilisateur",
    "script": "Le script Python complet",
    "dependencies": ["nom_dep_1", "nom_dep_2"]
{"}"}

Règles du JSON :
- "dependencies" : noms bruts uniquement (ex: "pywin32"), pas de commandes pip
- Pas de markdown autour du JSON, pas de ```, retourner le JSON brut directement
"""

    sub_conversation = [
        {
            "role": "system",
            "content": config
        }
    ]

    # prompt = """
    # Le niveau de la batterie et les performances de l'ordi
    # """

    sub_conversation.append(
        {
            "role": "user",
            "content": "Fait moi ceci avec un fond transparent :\n" + prompt + "\nAssure toi que le widget soit interactif pour répondre aux demandes des configurations"
        }
    )
    try:
        while True:
            # raw_response = Model.askModel( CODE_MODEL, sub_conversation, "high", MAX_RETRIES, Model.Verification.isJson )
            raw_response = Model.askModel( sub_conversation, Model.Verification.isJson )
            
            # if raw_response == "":
            #     print( "ai finished task, exiting..." )
            #     raise FunctionEnd( "End of function" )
            log( "Widget creation", f"model raw response : {raw_response}", "info" )
            try:
                response = json.loads( raw_response )
                try:
                    if response["script-finished"]:
                        raise FunctionEnd( "End of function" )
                except KeyError:
                    pass


                # print( json.dumps( response, indent=4 ) )
                log( "Widget creation", {"message": "model formatted response", "response": response}, "info" )

                sub_conversation.append(
                    {
                        "role": "assistant",
                        "content": raw_response
                    }
                )
                # print( response["message"] )
                with open( script, "w", encoding="utf-8" ) as f:
                    f.write( "# -*- coding: utf-8 -*-\n" )
                    f.write( response["script"] )

                try:
                    _ = response["depedencies"]
                    # print( "installing" )
                    for dependecie in response["depedencies"]:
                        command = f"pip3 install {dependecie}"
                        print( f"Installing : {command}" )
                        os.system( command )
                except KeyError:
                    pass

                # print( "executing" )
                try:
                    result = subprocess.run( ["python3", f"./{script}"], capture_output=True, text=True, check=True )
                    # Vérifier aussi s'il y a des erreurs dans stderr même si l'exécution a réussi
                    if result.stderr:
                        prompt = f"Avertissements ou erreurs lors de l'exécution:\n{result.stderr}\nSortie du programme:\n{result.stdout}"
                        if result.stderr.lower().find( "script closed normally by user" ) != -1:
                            raise FunctionEnd( "End of function" )
                        log( "Error for widget execution", {"error": result.stderr, "out": result.stdout}, "warning" )
                        # print( result.stderr )
                    else:
                        raise FunctionEnd( "End of function" )
                except subprocess.CalledProcessError as e:
                    prompt = f"Erreur lors de l'exécution du script (code {e.returncode}):\n{e.stderr}"
                    # print( e.stderr )
                    log( "Error for widget execution", {"error": str( e ), "info": e.stderr}, "warning" )
                    if e.stderr.lower().find( "script closed normally by user" ) != -1:
                        raise FunctionEnd( "End of function" )
                except Exception as e:
                    prompt = f"Erreur lors de l'exécution du script (code {e.returncode}):\n{e.stderr}"
                    # print( e )
                    log( "Error for widget execution", {"error": str( e ), "info": e.stderr}, "warning" )
                    if e.stderr.lower().find( "script closed normally by user" ) != -1:
                        raise FunctionEnd( "End of function" )
                
                sub_conversation.append(
                    {
                        "role": "user",
                        "content": prompt
                    }
                )
                # Json.write( sub_conversation, "a.json" )
                log( "Widget sub_conversation", sub_conversation, "info" )
            except json.JSONDecodeError:
                pass
            except KeyError:
                pass
    except FunctionEnd:
        return
    except KeyboardInterrupt:
        Json.write( sub_conversation, f"{DEBUG_PATH}conversation-debug-widget-{script}.json" )
    except NoResponseError as e:
        Json.write( sub_conversation, f"{DEBUG_PATH}conversation-debug-widget-{script}.json" )

loadPrint()#c

def createWidget( description ):
    sendNotification( "Widget créé" )
    widget_thread = threading.Thread( target=widget, args=( description, f"{CACHE_PATH}{time.time()}.py" ) )
    widget_thread.start()
    return "Widget affiché avec succès", False

loadPrint()#c

def _record_single(p: pyaudiowpatch.PyAudio, device_index: int, sample_rate: int,
                   channels: int, duration: int) -> np.ndarray | None:
    """Enregistre depuis un device via callback (non-bloquant)."""
    frames         = []
    num_chunks     = int(sample_rate / 1024 * duration)
    done_event     = threading.Event()

    try:
        stream = p.open(
            format=pyaudiowpatch.paInt16,
            channels=channels,
            rate=sample_rate,
            input=True,
            input_device_index=device_index,
            frames_per_buffer=1024,
            stream_callback=_record_stream_callback(frames, num_chunks, done_event),
        )
        stream.start_stream()
        done_event.wait(timeout=TIMEOUT)
        stream.stop_stream()
        stream.close()
    except Exception as e:
        return None

    if not frames:
        return None

    raw   = b"".join(frames)
    audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

    if channels == 2:
        audio = audio.reshape(-1, 2).mean(axis=1)

    if sample_rate != SAMPLE_RATE:
        try:
            from scipy.signal import resample_poly
            from math import gcd
            g     = gcd(SAMPLE_RATE, sample_rate)
            audio = resample_poly(audio, SAMPLE_RATE // g, sample_rate // g)
        except ImportError:
            new_len = int(len(audio) * SAMPLE_RATE / sample_rate)
            audio   = np.interp(
                np.linspace(0, len(audio) - 1, new_len),
                np.arange(len(audio)),
                audio,
            )

    return audio

loadPrint()#c

def _record_both_parallel(loopback_device: dict | None) -> tuple[np.ndarray | None, np.ndarray | None]:
    """
    Enregistre speaker et micro en parallèle via callbacks dans une seule
    instance PyAudio — évite le crash natif lié à 2 instances simultanées.
    """
    # ── Paramètres speaker ────────────────────────────────────────────────────
    speaker_params = None
    if loopback_device:
        speaker_params = (
            int(loopback_device["index"]),
            int(loopback_device["defaultSampleRate"]),
            min(int(loopback_device["maxInputChannels"]), 2),
        )

    # ── Paramètres micro ──────────────────────────────────────────────────────
    mic_params = None
    p_tmp = pyaudiowpatch.PyAudio()
    try:
        dev_info   = p_tmp.get_default_input_device_info()
        mic_params = (
            int(dev_info["index"]),
            int(dev_info["defaultSampleRate"]),
            1,
        )
    except Exception:
        pass
    finally:
        p_tmp.terminate()

    # ── Une seule instance PyAudio pour les deux streams ──────────────────────
    p = pyaudiowpatch.PyAudio()

    speaker_frames     = []
    mic_frames         = []
    speaker_done       = threading.Event()
    mic_done           = threading.Event()
    speaker_stream     = None
    mic_stream         = None

    try:
        if speaker_params:
            s_idx, s_rate, s_ch = speaker_params
            s_chunks = int(s_rate / 1024 * DURATION)
            speaker_stream = p.open(
                format=pyaudiowpatch.paInt16,
                channels=s_ch,
                rate=s_rate,
                input=True,
                input_device_index=s_idx,
                frames_per_buffer=1024,
                stream_callback=_record_stream_callback(speaker_frames, s_chunks, speaker_done),
            )
            speaker_stream.start_stream()

        if mic_params:
            m_idx, m_rate, m_ch = mic_params
            m_chunks = int(m_rate / 1024 * DURATION)
            mic_stream = p.open(
                format=pyaudiowpatch.paInt16,
                channels=m_ch,
                rate=m_rate,
                input=True,
                input_device_index=m_idx,
                frames_per_buffer=1024,
                stream_callback=_record_stream_callback(mic_frames, m_chunks, mic_done),
            )
            mic_stream.start_stream()

        # Attend que les deux aient fini (ou timeout)
        if speaker_params:
            speaker_done.wait(timeout=TIMEOUT)
        if mic_params:
            mic_done.wait(timeout=TIMEOUT)

    finally:
        for stream in (speaker_stream, mic_stream):
            if stream is not None:
                try:
                    stream.stop_stream()
                    stream.close()
                except Exception:
                    pass
        p.terminate()

    # ── Post-traitement ───────────────────────────────────────────────────────
    def process(frames: list, sample_rate: int, channels: int) -> np.ndarray | None:
        if not frames:
            return None
        raw   = b"".join(frames)
        audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
        if channels == 2:
            audio = audio.reshape(-1, 2).mean(axis=1)
        if sample_rate != SAMPLE_RATE:
            try:
                from scipy.signal import resample_poly
                from math import gcd
                g     = gcd(SAMPLE_RATE, sample_rate)
                audio = resample_poly(audio, SAMPLE_RATE // g, sample_rate // g)
            except ImportError:
                new_len = int(len(audio) * SAMPLE_RATE / sample_rate)
                audio   = np.interp(
                    np.linspace(0, len(audio) - 1, new_len),
                    np.arange(len(audio)),
                    audio,
                )
        return audio

    speaker_audio = process(speaker_frames, *speaker_params[1:]) if speaker_params else None
    mic_audio     = process(mic_frames,     *mic_params[1:])     if mic_params     else None

    if mic_audio is not None:
        mic_audio = np.clip(mic_audio * MIC_GAIN, -1.0, 1.0)

    if speaker_audio is not None:
        sf.write("recording_speaker.wav", speaker_audio, SAMPLE_RATE)

    if mic_audio is not None:
        sf.write("recording_mic.wav", mic_audio, SAMPLE_RATE)

    return speaker_audio, mic_audio

loadPrint()#c

async def identify(audio: np.ndarray, label: str = "") -> dict | None:
    shazam    = Shazam()
    sf.write(f"debug_{label}.wav", audio, SAMPLE_RATE)

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp_path = tmp.name
    try:
        sf.write(tmp_path, audio, SAMPLE_RATE)
        result = await shazam.recognize(tmp_path)
    finally:
        os.unlink(tmp_path)

    if result and result.get("matches"):
        return result
    return None

loadPrint()#c

def extract_track_info(result: dict) -> dict:
    track    = result.get("track", {})
    name     = track.get("title",    "Inconnu")
    artist   = track.get("subtitle", "Inconnu")
    sections = track.get("sections", [])

    album = "Inconnu"
    for section in sections:
        for meta in section.get("metadata", []):
            if meta.get("title", "").lower() == "album":
                album = meta.get("text", "Inconnu")

    genre       = track.get("genres", {}).get("primary", "Inconnu")
    publication = "Inconnu"
    for section in sections:
        for meta in section.get("metadata", []):
            if meta.get("title", "").lower() in ("released", "year", "année", "date de sortie"):
                publication = meta.get("text", "Inconnu")

    return {
        "name":        name,
        "artist":      artist,
        "album":       album,
        "genre":       genre,
        "publication": publication,
    }

loadPrint()#c

async def _recognize_music_async() -> dict:
    p               = pyaudiowpatch.PyAudio()
    loopback_device = get_default_wasapi_loopback_device(p)
    p.terminate()

    speaker_audio, mic_audio = _record_both_parallel(loopback_device)

    async def identify_speaker() -> dict | None:
        if speaker_audio is not None and rms(speaker_audio) > SPEAKER_SILENCE_THRESH:
            result = await identify(speaker_audio, "speaker")
            if result:
                return extract_track_info(result)
        return None

    async def identify_mic() -> dict | None:
        if mic_audio is not None and rms(mic_audio) > MIC_SILENCE_THRESH:
            result = await identify(mic_audio, "micro")
            if result:
                return extract_track_info(result)
        return None

    speaker_info, mic_info = await asyncio.gather(
        identify_speaker(),
        identify_mic(),
    )

    return {
        "speaker":    speaker_info,
        "microphone": mic_info,
    }

loadPrint()#c

def recognizeMusic() -> dict:
    """Point d'entrée public. Retourne un dict avec les infos de la musique détectée."""
    data = asyncio.run(_recognize_music_async())
    spotify_data = spotify.nowPlaying()
    speaker_data = data["speaker"]
    microphone_data = data["microphone"]
    to_return =  "Aucune chanson trouvé"
    if microphone_data != None:
        to_return = "Chanson trouvé sur le microphone :\n" + str( microphone_data )
    if speaker_data != None:
        to_return = "Chanson trouvé sur le microphone :\n" + str( speaker_data )
    if spotify_data != None:
        to_return = "Chanson trouvé sur le microphone :\n" + str( spotify_data )
    print( to_return )
    return to_return, True

loadPrint()#c

def setMusicState( state: bool ):
    global spotify

    if not IS_THERE_SPOTIFY:
        log( "Playing spotify error", "No spotify, Impossible de faire jouer de la musique", "error" )
        return "Impossible de faire jouer de la musique", True
    
    while True:
        devices = spotify.listDevices()
        # print( f"{devices=}" )
        log( "Spotify devices", devices, "info" )
        if devices == []:
            spotify.openSpotify()
        else:
            break


    if state:
        spotify.resume()
        return "La chanson a bien été repartie", False
    else:
        spotify.pause()
        return "La chanson a bien été pausé", False

loadPrint()#c

def changeMusicTrack( target: str ):
    global spotify

    if not IS_THERE_SPOTIFY:
        log( "Playing spotify error", "No spotify, Impossible de faire jouer de la musique", "error" )
        return "Impossible de faire jouer de la musique", True
    
    while True:
        devices = spotify.listDevices()
        # print( f"{devices=}" )
        log( "Spotify devices", devices, "info" )
        if devices == []:
            spotify.openSpotify()
        else:
            break

    if target == "next":
        spotify.nextTrack()
        return "La prochaine musique joue maintenant", False
    elif target == "previous":
        spotify.previousTrack()
        return "La musique précédente joue maintenant", False
    else:
        return f"Le choix \"{target}\" n'est pas valide, acceptés : \"next\" ou \"previous\"", True

loadPrint()#c

def playMusic( search, types, choosed_device, volume ):
    devices = spotify.listDevices()
    if not IS_THERE_SPOTIFY:
        log( "Playing spotify error", "No spotify, Impossible de faire jouer de la musique", "error" )
        return "Impossible de faire jouer de la musique", True
    try:
        while True:
            devices = spotify.listDevices()
            # print( f"{devices=}" )
            log( "Spotify devices", devices, "info" )
            if devices == []:
                spotify.openSpotify()
            else:
                break
        found = False
        for device in devices:
            if device["type"] == choosed_device:
                found = True
                device_id = device["id"]
        if not found:
            return "Appareil impossible à trouver. Assurez vous que l'application est ouverte sur l'appareil en question", True
        results, _ = spotify.search( search, types )
        spotify.play( results[0]["uri"], device_id )
        spotify.setVolume( volume, device_id )
        return "Succès pour faire jouer le titre", False
    except Exception as e:
        log( "Spotify error", str( e ), "error" )
        return "Erreur pour faire jouer le contenu", True
    # else:
    #     return "Type(s) non valide", True

loadPrint()#c

# =====================
# TOOL: openLink
# =====================
def openLink( query: str, is_direct_link ):
    if is_direct_link:
        success = webbrowser.open( query )
        if success:
            return f"ouverture de {query} réussie", False
        return f"ouverture de {query} raté", True
    
    for i in range( MAX_RETRIES ):
        try:
#             link = Model.askModel(
#                 WEB_MODEL,
#                 [
#                     {
#                         "role": "system",
#                         "content": """
# Ton role est de donner un lien web à entrer dans un navigateur.
# Tu dois uniquement donner le lien web et rien d'autre.
# Le lien que tu vas donner doit corresprondre le plus possible à la demande de l'utilisateur
# """
#                     },
#                     {
#                         "role": "user",
#                         "content": query
#                     }
#                 ],
#                 "high",
#                 MAX_RETRIES,
#                 Model.Verification.isLink
#             )
            # FIXME : Make ai search for real link, not just guess
            link = Model.askModel(
                [
                    {
                        "role": "system",
                        "content": """
Ton role est de donner un lien web à entrer dans un navigateur.
Tu dois uniquement donner le lien web et rien d'autre.
Le lien que tu vas donner doit corresprondre le plus possible à la demande de l'utilisateur
"""
                    },
                    {
                        "role": "user",
                        "content": query
                    }
                ],
                Model.Verification.isLink
            )

            success = webbrowser.open( link )
            if success:
                return f"ouverture de {link} réussie", False
        except NoResponseError as e:
            pass
    return f"ouverture de {link} raté", True

loadPrint()#c

# =====================
# TOOL: openApp
# =====================
def launchApp( app ):
    log( "Launching app", f"app {json.dumps( app, indent=4 )}", "info" )
    try:
        subprocess.Popen( [app["path"]], creationflags=subprocess.DETACHED_PROCESS, shell=False)
    except PermissionError:
        log( "Lauching app", f"not enough authorization for app {json.dumps( app, indent=4 )}", "error" )
        return "Permission insuffisante pour lancer cette application", True
    return "Application lancé avec succès", False

loadPrint()#c

def searchApp( apps: list, name: str ):
    found = []
    for app in apps:
        for word in name.lower().split( ' ' ):
            if word in app["name"].lower():
                found.append( app )
                break
    return found

loadPrint()#c

def appPath( apps, app: str ):
    print( f"{apps=}" )
    for i in range( MAX_RETRIES ):
        try:
#             path = Model.askModel(
#                 SIMPLE_MODEL,
#                 [
#                     {
#                         "role": "system",
#                         "content": f"""
# Voici une liste d'applications :
# {json.dumps(apps, indent=4, ensure_ascii=False)}
# L'utilisateur va te donner un nom d'application, et tu dois UNIQUEMENT ressortir le nom de l'application.
# Tu dois ressortir UNIQUEMENT le nom, rien d'autre.
# Le nom de l'application doit correspondre à un des noms dans la liste avec la clé "name".
# Les applications n'ont pas tout le temps le même nom, tu dois donc choisir l'application qui correspond le mieux à la demande de l'utilisateur, en te basant sur la liste d'applications que je t'ai donnée.
# Ne ressort RIEN D'AUTRE que le nom, absolument rien d'autre, pas ton raisonnement, par tes doutes, uniquement un nom valide pour l'exécution de l'application demandée par l'utilisateur.
# Si tu hésite entre plusieurs, donne uniquement UN nom entre ceux que tu hésites
#     """
#                     },
#                     {
#                         "role": "user",
#                         "content": app
#                     }
#                 ],
#                 "high",
#                 MAX_RETRIES,
#                 Model.Verification.rawResponse
#             )

            path = Model.askModel(
                [
                    {
                        "role": "system",
                        "content": f"""
Voici une liste d'applications :
{json.dumps(apps, indent=4, ensure_ascii=False)}
L'utilisateur va te donner un nom d'application, et tu dois UNIQUEMENT ressortir le nom de l'application.
Tu dois ressortir UNIQUEMENT le nom, rien d'autre.
Le nom de l'application doit correspondre à un des noms dans la liste avec la clé "name".
Les applications n'ont pas tout le temps le même nom, tu dois donc choisir l'application qui correspond le mieux à la demande de l'utilisateur, en te basant sur la liste d'applications que je t'ai donnée.
Ne ressort RIEN D'AUTRE que le nom, absolument rien d'autre, pas ton raisonnement, par tes doutes, uniquement un nom valide pour l'exécution de l'application demandée par l'utilisateur.
Si tu hésite entre plusieurs, donne uniquement UN nom entre ceux que tu hésites
    """
                    },
                    {
                        "role": "user",
                        "content": app
                    }
                ],
                Model.Verification.rawResponse
            )
            print( f"Found path: {path}" )
            found = False
            for i in range( len( apps ) ):
                if apps[i]["name"] == path:
                    found = True
                    return launchApp( apps[i] )
            if found:
                break
        except NoResponseError as e:
            pass
    return f"Impossible de trouver l'application {app}", True

loadPrint()#c

def openApp( app ):
    global get_all_apps_thread, APPLICATIONS
    print( f"searching for {app}..." )
    get_all_apps_thread.join()
    get_all_apps_thread = Substitute()
    APPLICATIONS = Json.read( f"{CACHE_PATH}applications.json" )
    search = searchApp( APPLICATIONS, app )
    APPLICATIONS = None
    return appPath( search, app ), False

# def openApp( app: str ):
#     app = app.lower()
#     if app == "spotify":
#         os.system( "spotify.exe" )
#     if app == "teams":
#         os.system( "ms-teams.exe" )
#     if app == "discord":
#         os.system( f"{os.path.expanduser("~")}/AppData/Local/Discord/Update.exe --processStart Discord.exe" )
#     if app == "vs code":
#         os.system( "code.exe" )
#     if app == "minecraft":
#         os.system( f"{os.path.expanduser("~")}/Desktop/Minecraft.lnk" )
#     return f"ouverture de {app} réussie",  False
    # return f"Link opened successfully ( {link} )" if webbrowser.open( link ) else "No link opened"

# def runCommand():
#     subprocess.run

loadPrint()#c

def doProtocol( name ):
    global PROTOCOLS, conversation
    for i in range( len( PROTOCOLS ) ):
        if name == PROTOCOLS[i]["name"]:
            if PROTOCOLS[i]["command"] == "/delete-memory":
                with conversation_mutex:
                    conversation = [ conversation[0], conversation[1] ]
                    if SERVER_URL:
                        requests.post( f"{SERVER_URL}/{SET_CONVERSATION}", json=conversation )
                    Json.write( conversation, CONVERSATION_PATH )
                sendNotification( "Historique effacé pour alléger la conversation" )
            else:
                subprocess.Popen( PROTOCOLS[i]["command"].split( '|' ), creationflags=subprocess.DETACHED_PROCESS, shell=True)
            break
    return f"protocol {name} execution success", False

loadPrint()#c

def autoEraseConversation():
    file_name = "conversation" + str(time.time()) + ".json"
    text = f"Votre historique est trop gros, nous allons l'effacer. Si vous voulez conserver certains éléments, le tout sera enregistré dans {file_name} dans votre dossier Téléchargements"
    print( text )
    GUI.setTextToDisplay( text )
    with open( f"{os.path.expanduser("~")}/Downloads/{file_name}", 'w', encoding="utf-8" ) as f:
        with conversation_mutex:
            json.dump( conversation, f, indent=4, ensure_ascii=False )
    if AUDIO:
        Sound.waitForSoundTofinish()
        Sound.generateVoice( text, VOICE )
        Sound.playVoice()
    doProtocol( settings["reset-protocol-name"] )


loadPrint()#c

authorized_extensions = [
    ".txt", ".py", ".json", ".csv", ".md", ".html", ".css", ".js", ".ts", ".java",
    ".c", ".cpp", ".h", ".hpp", ".cs", ".rb", ".php", ".xml", ".yml", ".yaml", ".ini", ".bat", ".sh", ".ps1",
    ".rtf", ".tex", ".log", ".conf", ".cfg", ".pl", ".go", ".swift", ".rs", ".dart", ".lua", ".r", ".jl", ".sql", ".asm"
]

def getFileList():
    try:
        files = os.listdir( f"{os.path.expanduser("~")}/Downloads" )
        for files in files:
            if not any( files.endswith(ext) for ext in authorized_extensions ):
                files.remove( files )
        return files, True
    except Exception as e:
        log( "Error while getting file list", str( e ), "error" )
        return "Erreur lors de la récupération de la liste des fichiers", True

loadPrint()#cà

def getFileContent( name ):
    try:
        if not any( name.endswith(ext) for ext in authorized_extensions ):
            return "Extension de fichier non autorisée", True
        with open( f"{os.path.expanduser("~")}/Downloads/{name}", 'r', encoding="utf-8" ) as f:
            content = f.read()
        return content, True
    except Exception as e:
        log( "Error while getting file content", str( e ), "error" )
        return "Erreur lors de la récupération du contenu du fichier", True

loadPrint()#c

def modifyFileContent( name, content ):
    try:
        if not any( name.endswith(ext) for ext in authorized_extensions ):
            return "Extension de fichier non autorisée", True
        with open( f"{os.path.expanduser("~")}/Downloads/{name}", 'w', encoding="utf-8" ) as f:
            f.write( content )
        return f"Le fichier {name} a bien été modifié", False
    except Exception as e:
        log( "Error while modifying file content", str( e ), "error" )
        return "Erreur lors de la modification du contenu du fichier", True

loadPrint()#c

def saveFile( name, content ):
    try:
        if os.path.exists( f"{os.path.expanduser("~")}/Downloads/{name}" ):
            return f"Le fichier {name} existe déjà", True
        file = open( f"{os.path.expanduser("~")}/Downloads/{name}", 'w', encoding="utf-8" )
        file.write( content )
        file.close()
        subprocess.Popen( ["notepad", f"{os.path.expanduser("~")}/Downloads/{name}"], creationflags=subprocess.DETACHED_PROCESS, shell=True)
        # os.system( f"notepad {os.path.expanduser("~")}/Downloads/{name}" )
        return f"Le fichier {name} a bien été créé", False
    except Exception as e:
        log( "Error while creating file", str( e ), "error" )
        return "Erreur lors de la création du fichier", True

loadPrint()#c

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

loadPrint()#c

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

loadPrint()#c

timer = None
chrono = StopWatch.chrono()

loadPrint()#c

def whenTimerFinished( say, audio ):
    global conversation
    sendNotification( say )
    if audio:
        Sound.waitForSoundTofinish()
        Sound.generateVoice( say, VOICE )
        Sound.playVoice()
    with conversation_mutex:
        conversation.append(
            {
                "role": "user",
                "content": "Timer terminé",
                "name": "timerFinished"
            }
        )

loadPrint()#c

def startTimer( say, duration ):
    global timer, AUDIO
    timer = StopWatch.timer( duration, whenTimerFinished, ( say, AUDIO ) )
    timer.start()
    return f"Timer de {duration} secondes parti", False

loadPrint()#c

def getRemainingTimerTime():
    global timer
    try:
        return "Il reste " + str( timer.getRemainingTime() ) + "s au timer", True
    except StopWatch.TimerNotStarted:
        return "Le timer n'a pas été parti ou est terminé", True

loadPrint()#c

def startChrono():
    global chrono
    chrono.resetChrono()
    chrono.start()
    return "Chronomètre parti", False

loadPrint()#c

def getChrono():
    global chrono
    try:
        chrono.stop()
        return str( chrono.getMesuredTime() ) + 's', True
    except StopWatch.ChronoNotStarted:
        return "Le chronomètre n'est pas parti.", True

loadPrint()#c

def getTime():
    try:
        return moment_actuel(), True
    except Exception as e:
        log( "Error while getting time", str( e ), "error" )
        return "Error pour obtenir le temps présent", True
    
loadPrint()#c

def getLocalisation() -> dict:
    """
    Retourne un dictionnaire avec :
      - ip_location      : position approximative via IP
      - windows_location : position précise via le service Windows (GPS/Wi-Fi)
      - comparison       : écart entre les deux sources
      - generated_at     : horodatage UTC
    """

    def _get_ip() -> dict:
        try:
            resp = requests.get(
                "http://ip-api.com/json/",
                params={"fields": "status,message,country,regionName,city,"
                                   "zip,lat,lon,isp,org,query"},
                timeout=10,
            )
            resp.raise_for_status()
            data = resp.json()
            if data.get("status") != "success":
                raise ValueError(data.get("message", "Réponse inattendue"))
            return {
                "method": "ip",
                "timestamp": datetime.datetime.now(datetime.UTC).isoformat(),
                "ip_address": data.get("query"),
                "isp": data.get("isp"),
                "organisation": data.get("org"),
                "country": data.get("country"),
                "region": data.get("regionName"),
                "city": data.get("city"),
                "zip": data.get("zip"),
                "latitude": data.get("lat"),
                "longitude": data.get("lon"),
                "accuracy_note": "Précision typique : ville (~5-50 km)",
            }
        except Exception as exc:
            return {"method": "ip", "error": str(exc)}

    def _get_windows() -> dict:
        try:
            import win32com.client
        except ImportError:
            return {"method": "windows",
                    "error": "pywin32 non installé (pip install pywin32)"}
        try:
            locator = win32com.client.Dispatch("Windows.Devices.Geolocation.Geolocator")

            access = locator.RequestAccessAsync()
            deadline = time.time() + 10
            while access.Status != 4 and time.time() < deadline:
                time.sleep(0.1)
            if access.Status == 4 and access.GetResults() != 0:
                return {"method": "windows", "error": "Accès à la localisation refusé"}

            locator.DesiredAccuracy = 0
            locator.DesiredAccuracyInMeters = 10

            op = locator.GetGeopositionAsync()
            deadline = time.time() + 30
            while op.Status != 4 and time.time() < deadline:
                time.sleep(0.2)
            if op.Status != 4:
                return {"method": "windows", "error": "Délai dépassé (30 s)"}

            pos   = op.GetResults()
            coord = pos.Coordinate
            geo   = coord.Point.Position

            accuracy = getattr(coord, "Accuracy", None)
            alt_acc  = getattr(coord, "AltitudeAccuracy", None)
            speed    = getattr(coord, "Speed",   None)
            heading  = getattr(coord, "Heading", None)
            src_map  = {0: "Unknown", 1: "Cellular", 2: "Satellite",
                        3: "WiFi", 4: "IPAddress", 5: "Default",
                        6: "Obfuscated", 7: "Other"}
            source = src_map.get(getattr(coord, "PositionSource", -1), "Unknown")

            return {
                "method": "windows",
                "timestamp": datetime.datetime.now(datetime.UTC).isoformat(),
                "latitude":            geo.Latitude,
                "longitude":           geo.Longitude,
                "altitude_m":          geo.Altitude if geo.Altitude != 0 else None,
                "accuracy_m":          round(accuracy, 2) if accuracy else None,
                "altitude_accuracy_m": round(alt_acc, 2)  if alt_acc  else None,
                "speed_ms":            round(speed, 2)    if speed    else None,
                "heading_deg":         round(heading, 1)  if heading  else None,
                "position_source":     source,
                "accuracy_note":       "Précision typique : GPS ~5 m, Wi-Fi ~15-40 m",
            }
        except Exception as exc:
            return {"method": "windows", "error": str(exc)}

    def _compare(ip: dict, win: dict) -> dict:
        if "error" in ip or "error" in win:
            return {"note": "Comparaison impossible (données manquantes)"}
        try:
            R = 6371.0
            phi1, phi2 = math.radians(ip["latitude"]),  math.radians(win["latitude"])
            dlat = math.radians(win["latitude"]  - ip["latitude"])
            dlon = math.radians(win["longitude"] - ip["longitude"])
            a = math.sin(dlat/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlon/2)**2
            dist = round(R * 2 * math.asin(math.sqrt(a)), 3)
            return {
                "distance_km": dist,
                "distance_note": (
                    "Écart faible" if dist < 5 else
                    "Écart modéré" if dist < 20 else
                    "Écart important"
                ),
                "win_accuracy_m": win.get("accuracy_m"),
                "win_source":     win.get("position_source"),
            }
        except Exception as exc:
            return {"note": f"Calcul impossible : {exc}"}

    ip_data  = _get_ip()
    win_data = _get_windows()

    return {
        "generated_at":     datetime.datetime.now(datetime.UTC).isoformat(),
        "ip_location":      ip_data,
        "windows_location": win_data,
        "comparison":       _compare(ip_data, win_data),
    }, True

loadPrint()#c

def weather(lat: float = None, lon: float = None, city: str = None) -> dict:
    """
    Retourne un dictionnaire complet avec les données météo actuelles.

    Si lat/lon ne sont pas fournis, la localisation est détectée
    automatiquement via l'adresse IP publique (précision ~ville).

    Paramètres:
        lat  (float | None): Latitude  — None = détection automatique
        lon  (float | None): Longitude — None = détection automatique
        city (str   | None): Nom de la ville (optionnel, pour l'affichage)

    Retourne:
        dict: Données météo complètes ou dict avec clé "error" en cas d'échec.
    """

    def _get_location_auto() -> dict:
        """
        Détecte automatiquement la localisation via 3 méthodes en cascade :
        1. ip-api.com       — IP géolocation (précision ~ville)
        2. ipwho.is         — Fallback IP géolocation
        3. ipinfo.io        — Dernier recours IP géolocation

        Retourne un dict avec les clés : lat, lon, city, region, country,
        ip, isp, timezone  — ou lève une RuntimeError si tout échoue.
        """
        providers = [
            {
                "url": "http://ip-api.com/json/",
                "map": {
                    "lat":      lambda d: d.get("lat"),
                    "lon":      lambda d: d.get("lon"),
                    "city":     lambda d: d.get("city", ""),
                    "region":   lambda d: d.get("regionName", ""),
                    "country":  lambda d: d.get("country", ""),
                    "ip":       lambda d: d.get("query", ""),
                    "isp":      lambda d: d.get("isp", ""),
                    "timezone": lambda d: d.get("timezone", ""),
                },
                "ok": lambda d: d.get("status") == "success",
            },
            {
                "url": "https://ipwho.is/",
                "map": {
                    "lat":      lambda d: d.get("latitude"),
                    "lon":      lambda d: d.get("longitude"),
                    "city":     lambda d: d.get("city", ""),
                    "region":   lambda d: d.get("region", ""),
                    "country":  lambda d: d.get("country", ""),
                    "ip":       lambda d: d.get("ip", ""),
                    "isp":      lambda d: d.get("connection", {}).get("isp", ""),
                    "timezone": lambda d: d.get("timezone", {}).get("id", ""),
                },
                "ok": lambda d: d.get("success", False),
            },
            {
                "url": "https://ipinfo.io/json",
                "map": {
                    "lat":      lambda d: float(d.get("loc", "0,0").split(",")[0]),
                    "lon":      lambda d: float(d.get("loc", "0,0").split(",")[1]),
                    "city":     lambda d: d.get("city", ""),
                    "region":   lambda d: d.get("region", ""),
                    "country":  lambda d: d.get("country", ""),
                    "ip":       lambda d: d.get("ip", ""),
                    "isp":      lambda d: d.get("org", ""),
                    "timezone": lambda d: d.get("timezone", ""),
                },
                "ok": lambda d: "loc" in d,
            },
        ]

        for provider in providers:
            try:
                resp = requests.get(provider["url"], timeout=5,
                                    headers={"User-Agent": "WeatherApp/1.0"})
                resp.raise_for_status()
                data = resp.json()
                if provider["ok"](data):
                    m = provider["map"]
                    return {key: fn(data) for key, fn in m.items()}
            except Exception:
                continue  # essaie le prochain fournisseur

        raise RuntimeError(
            "Impossible de détecter la localisation automatiquement "
            "(tous les fournisseurs IP ont échoué)."
        )

    # ── Détection automatique de la localisation ──────────────────────────────
    auto_location = {}
    if lat is None or lon is None:
        try:
            auto_location = _get_location_auto()
            lat  = auto_location["lat"]
            lon  = auto_location["lon"]
            city = city or auto_location.get("city", "")
        except RuntimeError as e:
            return {"error": str(e)}

    # --- 1. Météo actuelle + prévisions horaires/journalières ---
    weather_url = "https://api.open-meteo.com/v1/forecast"
    weather_params = {
        "latitude": lat,
        "longitude": lon,
        "current": [
            "temperature_2m",
            "relative_humidity_2m",
            "apparent_temperature",
            "is_day",
            "precipitation",
            "rain",
            "snowfall",
            "weather_code",
            "cloud_cover",
            "pressure_msl",
            "surface_pressure",
            "wind_speed_10m",
            "wind_direction_10m",
            "wind_gusts_10m",
        ],
        "hourly": [
            "temperature_2m",
            "precipitation_probability",
            "precipitation",
            "wind_speed_10m",
            "uv_index",
            "visibility",
        ],
        "daily": [
            "weather_code",
            "temperature_2m_max",
            "temperature_2m_min",
            "apparent_temperature_max",
            "apparent_temperature_min",
            "sunrise",
            "sunset",
            "daylight_duration",
            "uv_index_max",
            "precipitation_sum",
            "precipitation_probability_max",
            "wind_speed_10m_max",
            "wind_gusts_10m_max",
        ],
        "timezone": auto_location.get("timezone") or "auto",
        "forecast_days": 7,
    }

    # --- 2. Géocodage inverse pour obtenir l'adresse complète ---
    geo_url = "https://nominatim.openstreetmap.org/reverse"
    geo_params = {
        "lat": lat,
        "lon": lon,
        "format": "json",
    }

    # Codes météo WMO → description lisible
    WMO_CODES = {
        0: "Ciel dégagé", 1: "Principalement dégagé", 2: "Partiellement nuageux",
        3: "Couvert", 45: "Brouillard", 48: "Brouillard givrant",
        51: "Bruine légère", 53: "Bruine modérée", 55: "Bruine dense",
        61: "Pluie légère", 63: "Pluie modérée", 65: "Pluie forte",
        71: "Neige légère", 73: "Neige modérée", 75: "Neige forte",
        77: "Grains de neige", 80: "Averses légères", 81: "Averses modérées",
        82: "Averses violentes", 85: "Averses de neige légères",
        86: "Averses de neige fortes", 95: "Orage", 96: "Orage avec grêle légère",
        99: "Orage avec grêle forte",
    }

    try:
        w_resp = requests.get(weather_url, params=weather_params, timeout=10)
        w_resp.raise_for_status()
        w_data = w_resp.json()
    except requests.RequestException as e:
        return {"error": f"Impossible de récupérer la météo : {e}"}

    try:
        g_resp = requests.get(geo_url, params=geo_params,
                              headers={"User-Agent": "WeatherApp/1.0"}, timeout=5)
        g_resp.raise_for_status()
        g_data = g_resp.json()
        address = g_data.get("display_name", city)
        address_details = g_data.get("address", {})
    except requests.RequestException:
        address = city
        address_details = {}

    cur = w_data.get("current", {})
    daily = w_data.get("daily", {})
    hourly = w_data.get("hourly", {})
    units = w_data.get("current_units", {})

    # Index de l'heure actuelle dans les données horaires
    now_iso = cur.get("time", "")
    hourly_times = hourly.get("time", [])
    try:
        hour_idx = hourly_times.index(now_iso)
    except ValueError:
        hour_idx = 0

    weather_code = cur.get("weather_code", -1)

    result = {
        # ── Localisation ──────────────────────────────────────────────
        "location": {
            "city": address_details.get("city") or address_details.get("town") or city,
            "region": address_details.get("state", ""),
            "country": address_details.get("country", ""),
            "timezone": w_data.get("timezone", ""),
            "ip": auto_location.get("ip", ""),
            "isp": auto_location.get("isp", ""),
            "geolocation_method": "ip-geolocation (auto)" if auto_location else "manuel",
        },

        # ── Conditions actuelles ──────────────────────────────────────
        "current": {
            "timestamp": cur.get("time"),
            "is_day": bool(cur.get("is_day", 1)),
            "weather_code": weather_code,
            "condition": WMO_CODES.get(weather_code, "Inconnu"),
            "temperature_c": cur.get("temperature_2m"),
            "feels_like_c": cur.get("apparent_temperature"),
            "humidity_percent": cur.get("relative_humidity_2m"),
            "precipitation_mm": cur.get("precipitation"),
            "rain_mm": cur.get("rain"),
            "snowfall_cm": cur.get("snowfall"),
            "cloud_cover_percent": cur.get("cloud_cover"),
            "pressure_hpa": cur.get("pressure_msl"),
            "surface_pressure_hpa": cur.get("surface_pressure"),
            "wind_speed_kmh": cur.get("wind_speed_10m"),
            "wind_direction_deg": cur.get("wind_direction_10m"),
            "wind_gusts_kmh": cur.get("wind_gusts_10m"),
        },

        # ── Données horaires (heure actuelle) ────────────────────────
        "current_hour_forecast": {
            "precipitation_probability_percent": (
                hourly.get("precipitation_probability", [None])[hour_idx]
            ),
            "uv_index": hourly.get("uv_index", [None])[hour_idx],
            "visibility_m": hourly.get("visibility", [None])[hour_idx],
        },

        # ── Prévisions 7 jours ────────────────────────────────────────
        "daily_forecast": [
            {
                "date": daily["time"][i],
                "condition": WMO_CODES.get(daily["weather_code"][i], "Inconnu"),
                "weather_code": daily["weather_code"][i],
                "temp_max_c": daily["temperature_2m_max"][i],
                "temp_min_c": daily["temperature_2m_min"][i],
                "feels_like_max_c": daily["apparent_temperature_max"][i],
                "feels_like_min_c": daily["apparent_temperature_min"][i],
                "sunrise": daily["sunrise"][i],
                "sunset": daily["sunset"][i],
                "daylight_duration_sec": daily["daylight_duration"][i],
                "uv_index_max": daily["uv_index_max"][i],
                "precipitation_sum_mm": daily["precipitation_sum"][i],
                "precipitation_probability_max_percent": daily["precipitation_probability_max"][i],
                "wind_speed_max_kmh": daily["wind_speed_10m_max"][i],
                "wind_gusts_max_kmh": daily["wind_gusts_10m_max"][i],
            }
            for i in range(len(daily.get("time", [])))
        ],

        # ── Métadonnées ───────────────────────────────────────────────
        "meta": {
            "source": "Open-Meteo (https://open-meteo.com)",
            "geocoding": "OpenStreetMap Nominatim",
            "fetched_at": datetime.datetime.now().isoformat(),
            "units": {
                "temperature": "°C",
                "wind_speed": "km/h",
                "precipitation": "mm",
                "snowfall": "cm",
                "pressure": "hPa",
                "visibility": "mètres",
            },
        },
    }

    return result

def getWeather():
    # try:
    data = weather()
    
    # Vérifier si une erreur s'est produite
    # print( json.dumps( indent=4, obj=data ) )
    if "error" in str( data ):
        log( "Exception when get weather", data["error"], "error" )
        return "Erreur pour obtenir la météo", False
    log( "Result raw getWeather", data, "debug" )
    current = data["current"]
    forecast = data["daily_forecast"][0]

    # print( "Getting localisation..." )
    location, _ = getLocalisation()
    log( "Result raw getLocalisaiton", location, "debug" )
    # print( json.dumps( location, indent=4 ) )
    location = location["ip_location"]
    # print( json.dumps( location, indent=4 ) )
    wind_direction = ""
    # print( f"{current["wind_direction_deg"]=}" )
    wind_degrees = current["wind_direction_deg"]
    if 360 - 22.5 < wind_degrees or wind_degrees < 22.5:
        wind_direction = "nord"
    elif wind_degrees < 67.5:
        wind_direction = "nord-est"
    elif wind_degrees < 112.5:
        wind_direction = "est"
    elif wind_degrees < 157.5:
        wind_direction = "sud-est"
    elif wind_degrees < 202.5:
        wind_direction = "sud"
    elif wind_degrees < 247.5:
        wind_direction = "sud-ouest"
    elif wind_degrees < 292.5:
        wind_direction = "ouest"
    elif wind_degrees < 337.5:
        wind_direction = "nord-ouest"
    else:
        wind_direction = "nord"

    # print( f"{location=}, {current=}, {wind_direction=}" )
    try:
        to_return = f"""
En ce moment, à {location["city"]}, {location["region"]}, {location["country"]}, le {current["timestamp"]}, il fait {current["temperature_c"]}°C.
La température ressentie est de {current["feels_like_c"]}°C avec une humidité de {current["humidity_percent"]} %.
Le ciel est {current["condition"]} et recouvert de nuages à {current["cloud_cover_percent"]} %.
Il y a {current["precipitation_mm"]} mm de précipitations, {current["rain_mm"]} mm de pluie et {current["snowfall_cm"]} cm de neige.
Le vent souffle à {current["wind_speed_kmh"]} km/h avec des rafales à {current["wind_gusts_kmh"]} km/h en provenance du {wind_direction}.

La condition prévue est {forecast["condition"]}, avec une température maximale de {forecast["temp_max_c"]}°C ressentie {forecast["feels_like_max_c"]}°C et une température minimale de {forecast["temp_min_c"]}°C ressentie {forecast["feels_like_min_c"]}°C.
Le soleil se lèvera à {forecast["sunrise"]} et se couchera à {forecast["sunset"]}.
La durée du jour sera de {forecast["daylight_duration_sec"]} secondes. L'indice UV sera de {forecast["uv_index_max"]}.
Les précipitations attendues sont de {forecast["precipitation_sum_mm"]} mm avec une probabilité de {forecast["precipitation_probability_max_percent"]} %.
Les rafales de vent seront de maximum {forecast["wind_gusts_max_kmh"]} km/h avec du vent à maximum {forecast["wind_speed_max_kmh"]} km/h.
"""
    except Exception as e:
        log( "Error while creating simple text for weather", {"error": str( e ), "location": location, "current": current, "forecast": forecast}, "error" )
        to_return = "Erreur lors de l'obtention de la météo"
    # to_return = {
    #     "localisation": location,
    #     "current": current,
    #     "forecast": forecast
    # }
    print( to_return )
    return to_return, True
    # except Exception as e:
    #     log( "Exception when get weather", str( e ), "error" )
        # return "Erreur pour obtenir la météo", False


loadPrint()#c

logger = logging.getLogger(__name__)

loadPrint()#c

def _decode_header(value: str) -> str:
    if not value:
        return ""
    parts = decode_header(value)
    result = []
    for part, charset in parts:
        if isinstance(part, bytes):
            result.append(part.decode(charset or "utf-8", errors="replace"))
        else:
            result.append(str(part))
    return " ".join(result).strip()

loadPrint()#c

def _extract_body(msg: email.message.Message) -> dict:
    plain, html = [], []
    if msg.is_multipart():
        for part in msg.walk():
            if "attachment" in str(part.get("Content-Disposition", "")):
                continue
            payload = part.get_payload(decode=True)
            if payload is None:
                continue
            charset = part.get_content_charset() or "utf-8"
            text = payload.decode(charset, errors="replace")
            if part.get_content_type() == "text/plain":
                plain.append(text)
            elif part.get_content_type() == "text/html":
                html.append(text)
    else:
        payload = msg.get_payload(decode=True)
        if payload:
            charset = msg.get_content_charset() or "utf-8"
            text = payload.decode(charset, errors="replace")
            if msg.get_content_type() == "text/html":
                html.append(text)
            else:
                plain.append(text)
    return {"plain": "\n".join(plain).strip(), "html": "\n".join(html).strip()}

loadPrint()#c

def _get_attachments(msg: email.message.Message) -> list:
    attachments = []
    if msg.is_multipart():
        for part in msg.walk():
            if "attachment" in str(part.get("Content-Disposition", "")):
                attachments.append(_decode_header(part.get_filename() or "unknown"))
    return attachments

loadPrint()#c

def _connect(host: str, port: int, address: str, password: str) -> imaplib.IMAP4_SSL:
    """Open a fresh authenticated IMAP connection."""
    imap = imaplib.IMAP4_SSL(host, port)
    imap.login(address, password)
    return imap

loadPrint()#c

def _safe_logout(imap: imaplib.IMAP4_SSL) -> None:
    """Best-effort close/logout — never raises."""
    try:
        imap.close()
    except Exception:
        pass
    try:
        imap.logout()
    except Exception:
        pass

loadPrint()#c

def getEmail(
    address: str,
    password: str,
    folder: str = "INBOX",
    retries: int = 3,
    retry_delay: float = 2.0,
) -> list[dict]:
    """
    Retourne un array de dicts représentant chaque email non lu.

    Paramètres
    ----------
    address     : adresse email complète (ex: moi@gmail.com)
    password    : mot de passe d'application
    folder      : dossier IMAP à lire (INBOX par défaut)
    retries     : nombre de tentatives en cas d'erreur IMAP
    retry_delay : secondes d'attente entre chaque tentative

    Retour
    ------
    [
        {
            "id":           "42",
            "date":         "2024-03-15T10:30:00+00:00",
            "from":         "Alice <alice@example.com>",
            "to":           "Bob <bob@example.com>",
            "subject":      "Bonjour",
            "content-plain": "Contenu texte brut",
            "content-HTML":  "<p>Contenu HTML</p>",
            "attachments":  ["document.pdf"]
        },
        ...
    ]
    """
    domain = address.split("@")[-1].lower()
    host, port = IMAP_SERVERS.get(domain, (f"imap.{domain}", 993))

    last_exc: Exception | None = None

    for attempt in range(1, retries + 1):
        imap: imaplib.IMAP4_SSL | None = None
        try:
            imap = _connect(host, port, address, password)
            imap.select(folder)

            _, data = imap.search(None, "UNSEEN")
            ids = data[0].split()

            emails = []
            for uid in ids:
                _, raw = imap.fetch(uid, "(RFC822)")
                if not raw or raw[0] is None:
                    continue
                msg = email.message_from_bytes(raw[0][1])
                body = _extract_body(msg)

                date_str = msg.get("Date", "")
                try:
                    date = parsedate_to_datetime(date_str).isoformat()
                except Exception:
                    date = date_str

                emails.append({
                    "id":            uid.decode(),
                    "date":          date,
                    "from":          _decode_header(msg.get("From", "")),
                    "to":            _decode_header(msg.get("To", "")),
                    "subject":       _decode_header(msg.get("Subject", "")),
                    "content-plain": body["plain"],
                    "content-HTML":  body["html"],
                    "attachments":   _get_attachments(msg),
                })

            return emails  # success — exit immediately

        except (imaplib.IMAP4.abort, imaplib.IMAP4.error, OSError) as exc:
            last_exc = exc
            logger.warning("IMAP attempt %d/%d failed: %s", attempt, retries, exc)
            if imap is not None:
                _safe_logout(imap)
            if attempt < retries:
                time.sleep(retry_delay)

    return []
    # raise ConnectionError(
    #     f"IMAP connection failed after {retries} attempts: {last_exc}"
    # ) from last_exc

loadPrint()#c

# =====================
# TOOL: sendEmail
# =====================
def sendEmail( receiver: str, subject: str, text: str ):
    if receiver == "user-email":
        receiver = USER_EMAIL
    else:
        found = False
        for contact in CONTACT_LIST:
            if receiver == contact["name"]:
                receiver = contact["email"]
                found = True
                break
        if receiver.find( '@' ) != -1 and receiver.find( ".com" ) != -1:
            found = True
        if not found:
            return f"aucun contact trouvé pour {receiver}", True
    msg = MIMEText( text )
    msg["Subject"] = subject
    msg["From"] = EMAIL
    msg["To"] = receiver

    # print( f"{receiver=}, {subject=}, {text=}" )

    try:
        with smtplib.SMTP( SMTP_SERVER, SMTP_PORT ) as server:
            server.starttls()
            server.login( EMAIL, EMAIL_PASSWORD )
            server.sendmail( EMAIL, receiver, msg.as_string() )
        sendNotification( f"email envoyé à {receiver}" )
        log( "Email sent", "", 'info' )
    except Exception as e:
        log( "Email error", str( e ), 'error' )
        return "Envoie du courriel raté", True
    
    return "Envoie du courriel réussi", False

loadPrint()#c

# =====================
# TOOL: sleepSystem
# =====================
def sleepSystem( exception, audio ):
    global conversation, called, AUDIO, fast_called, check_audio_call
    time.sleep( 1 )
    Sound.waitForSoundTofinish()
    fast_called = False
    AUDIO = True
    GUI.textInput( False )
    GUI.setTextToDisplay( '' )
    GUI.displayRika( False )
    called = False
    # conversation.append(
    #     {
    #         "role": "system",
    #         "content": f"{moment()}"
    #     }
    # )
    with conversation_mutex:
        if SERVER_URL:
            requests.post( f"{SERVER_URL}/{SET_CONVERSATION}", json=conversation )
        Json.write( conversation, CONVERSATION_PATH )
        conversation = None
    if audio:
        Sound.playFile( CONFIRMATION_SOUND, True )
    if exception:
        raise ExitAgent()
    # exit( 0 )

loadPrint()#c

# =====================
# TOOL: getImage
# =====================
# cap.release()
def getImage( type ):
    if type == "screenshot":
        with mss.mss() as sct:
            # Obtenir la position du curseur
            from ctypes import Structure, POINTER, pointer, CDLL, c_long
            
            class POINT(Structure):
                _fields_ = [("x", c_long), ("y", c_long)]
            
            GetCursorPos = CDLL('user32').GetCursorPos
            pt = POINT()
            GetCursorPos(pointer(pt))
            cursor_x, cursor_y = pt.x, pt.y
            
            # Trouver l'écran contenant le curseur
            cursor_monitor = None
            for i, monitor in enumerate( sct.monitors[1:], start=1 ):
                if (monitor["left"] <= cursor_x <= monitor["left"] + monitor["width"] and
                    monitor["top"] <= cursor_y <= monitor["top"] + monitor["height"]):
                    cursor_monitor = (i, monitor)
                    break
            
            # Si aucun écran n'est trouvé, utiliser le premier écran
            if cursor_monitor is None:
                cursor_monitor = (1, sct.monitors[1])
            
            # Capturer uniquement l'écran du curseur
            i, monitor = cursor_monitor
            shot = sct.grab( monitor )
            img = Image.frombytes( "RGB", shot.size, shot.rgb )
            path = os.path.join( SCREENSHOT_DIR, f"screen_{i}.jpg" )
            img.save( path )

        return f"Screenshot capturé de l'écran {i}"

    if type == "webcam":
            cap = cv2.VideoCapture( WEBCAM_PORT )
            
            if not cap.isOpened():
                cap = cv2.VideoCapture( 0 )
    
            ret, frame = None, None
    
            for i in range( 10 ):
                ret, frame = cap.read()
                cv2.waitKey( 1 )
    
            average_color = frame.mean( axis=0 ).mean( axis=0 )
            average_color = (
                int( tuple( average_color )[0] ),
                int( tuple( average_color )[1] ),
                int( tuple( average_color )[2] )
            )
    
            average_color = sum( average_color )/3
    
            print( average_color )
    
            if average_color < 10 or not ret:
                cap = cv2.VideoCapture( 0 )
            
            for i in range( 10 ):
                    ret, frame = cap.read()
                    cv2.waitKey( 1 )
    
            if not ret:
                return "Erreur webcam"
            
            cap.release()
            cv2.imwrite( WEBCAM_PATH, frame )
            return "Image webcam capturée"

    return "Type invalide"

loadPrint()#c

# =====================
# TOOL: analyseImage
# =====================
def analyseImage( type, prompt, renew ):
    messages = []
    if renew:
        getImage( type )

    log( "analyseImage", {"type": type, "prompt": prompt, "renew": renew}, "debug" )

    if type == "screenshot":
        files = sorted( 
            f for f in os.listdir( SCREENSHOT_DIR )
            if f.lower().endswith( ".jpg" )
        )

        if not files:
            if renew:
                return "Aucun screenshot disponible", True
            else:
                return analyseImage( type, prompt, True )
        images = []
        for file in files:
            path = os.path.join( SCREENSHOT_DIR, file )
            image_b64 = image_to_base64( path )
            images.append( image_b64 )

    elif type == "webcam":
        if not os.path.exists( WEBCAM_PATH ):
            return "Aucune image webcam disponible", True

        image_b64 = image_to_base64( WEBCAM_PATH )

    else:
        return "Type invalide", True

    print( "ask model for vision" )
    try:
        # response = Model.askModel( VISION_MODEL, messages, "high", MAX_RETRIES, Model.Verification.rawResponse )
        response = Model.askVisionModel( image_b64, prompt )
    except NoResponseError as e:
        return f"Erreur lors de l'anaylse de l'image", True

    return f"voici le contenu de image. Ne te concentre que sur l'essentiel que {USERNAME} t'a demandé. Fait ce que {USERNAME} te demande de faire avec : " + response, True

loadPrint()#c

def removeEmojis( text ):
    emoji_pattern = re.compile(
        '['
        "\U0001F600-\U0001F64F"
        "\U0001F300-\U0001F5FF"
        "\U0001F680-\U0001F6FF"
        "\U0001F1E0-\U0001F1FF"
        "\U00002700-\U000027BF"
        "\U0001F900-\U0001F9FF"
        "\U00002600-\U000026FF"
        "\U00002B50-\U00002B55"
        "]+",
        flags=re.UNICODE
    )
    return emoji_pattern.sub( r'', text )

loadPrint()#c


# def splitForSpeach( text ):
#     """
#     Split une string selon '.', ',' et '`'
#     Retourne une liste de dict :
#     [{"word": mot, "lang": lang}, ...]

#     La langue est 'fr' par défaut.
#     Chaque fois que le séparateur est '`', la langue toggle entre 'fr' et 'en'.
#     """

#     separators = {'.', ',', '`'}
#     result = []

#     current_word = ""
#     current_lang = "fr"

#     for char in text:
#         if char in separators:
#             # Si on a un mot en cours, on l'ajoute
#             if current_word.strip():
#                 result.append( {
#                     "word": current_word.strip(),
#                     "lang": current_lang
#                 } )
#                 current_word = ""

#             # Si le séparateur est ` → toggle langue
#             if char == "`":
#                 current_lang = "en" if current_lang == "fr" else "fr"
#         else:
#             current_word += char

#     # Ajouter le dernier mot si présent
#     if current_word.strip():
#         result.append( {
#             "word": current_word.strip(),
#             "lang": current_lang
#         } )

#     return result

def summarized( response: str ):
    if len( response.split( ' ' ) ) < 50:
        return response
    print( "ask model for summary" )
    for i in range( MAX_RETRIES ):
        try:
#             summary = Model.askModel(
#                 SIMPLE_MODEL,
#                 [
#                     {
#                         "role": "system",
#                         "content": """
# Ressort moi uniquement du Json avec ce format exact, sans rien d'autre :
# {
#     "message": "résumé du texte à dire à l'utilisateur, en français, concis. Garde le contenu général pour le raccourcir",
# }
# Ne met pas de caractères de mise en forme dans le message, comme des astérisques, des accents, ou des emojis.
# Juste du texte brut, sans retour à la ligne.
# Ne coupe pas les phrases au milieu, garde les phrases entières.
# Raccourcis le message d'origine sans omettre d'informations importantes.
# Le résultat doit OBLIGATOIREMENT avoir moins de 50 mots
# Garde le plus d'informations importantes possible en respectant la limite de mots
#         """,
#                         "name": "instructions"
#                     },
#                     {
#                         "role": "user",
#                         "content": response
#                     }
#                 ],
#                 "none",
#                 MAX_RETRIES,
#                 Model.Verification.isJson
#             )
            summary = Model.askModel(
                [
                    {
                        "role": "system",
                        "content": """
Ressort moi uniquement du Json avec ce format exact, sans rien d'autre :
{
    "message": "résumé du texte à dire à l'utilisateur, en français, concis. Garde le contenu général pour le raccourcir",
}
Ne met pas de caractères de mise en forme dans le message, comme des astérisques, des accents, ou des emojis.
Juste du texte brut, sans retour à la ligne.
Ne coupe pas les phrases au milieu, garde les phrases entières.
Raccourcis le message d'origine sans omettre d'informations importantes.
Le résultat doit OBLIGATOIREMENT avoir moins de 50 mots
Garde le plus d'informations importantes possible en respectant la limite de mots
        """,
                        "name": "instructions"
                    },
                    {
                        "role": "user",
                        "content": response
                    }
                ],
                Model.Verification.isJson
            )
        except NoResponseError as e:
            return response

    try:
        return json.loads( summary )["message"]
    except JSONDecodeError:
        return summary

loadPrint()#c

def treatTextResponse( response: str ):
    return response.replace( "**", '' ).replace( "‑", "-" )

loadPrint()#c

def treatAudioResponse( response ):

    # print( f"{AUDIO=}" )
    # print( "treatAudioResponse", response )

    say_response = response
    say_response = say_response.replace( '*', '' )
    say_response = removeEmojis( say_response )
    say_response = say_response.replace( '\n', '.' )


    say_response = say_response.split( "```" )
    code = 0
    for i in range( len( say_response ) ):
        if i % 2 == 1:
            extracted_code = say_response[i]

            extracted_code = extracted_code.split( "\n" )
            del extracted_code[0]
            extracted_code = "\n".join( extracted_code )

            planguage = extracted_code.split( '\n' )[0].replace( "```", '' )
            try:
                while os.path.exists( "./code/code-" + planguage + '-' + str( code ) + '.' + file_extensions[planguage.lower()] ):
                    code = random.randint( 1000, 9999 )
            except KeyError:
                while os.path.exists( "./code/code-" + planguage + '-' + str( code ) + ".txt" ):
                    code = random.randint( 1000, 9999 )

            say_response[i] = "extrait de code " + planguage + " numéro " + str( code ) + ", enregistré sur le pc"

    say_response = ' '.join( say_response )
    
    # for i in range( len( prononciation ) ):
    #     while say_response.find( list( prononciation.keys() )[i] ) != -1:
    #         say_response = say_response.replace( list( prononciation.keys() )[i], prononciation[list( prononciation.keys() )[i]] )
    
    # say_response = say_response.split( '`' )
    say_response = say_response.replace( '`', '' )

    Sound.waitForSoundTofinish()
    Sound.generateVoice( say_response, VOICE )
    Sound.playVoice()

loadPrint()#c

def getUserInput():
    # print( "getting input" )
    user_input = ''
    if AUDIO:
        Sound.waitForSoundTofinish()
        # user_input = Sound.listen()
        user_input = Sound.listenSRWhisper()
        # print( user_input )
    else:
        # user_input = input( "YOU > " )
        while True:
            # print( GUI.getTextInputState() )
            if GUI.getTextInputState() == "hidden":
                break
            time.sleep( 1 )
        GUI.textInput( True )
        while True:
            time.sleep( 1 )
            user_input = GUI.getInput()
            if user_input:
                GUI.textInput( False )
                break
    print( f"YOU > {user_input}" )
    return user_input

loadPrint()#c

def treatResponse( response: str ):
    if len( response ) != 0:
        treated_text = treatTextResponse( response )
        GUI.setTextToDisplay( treated_text )
        if AUDIO:
            treatAudioResponse( response )
        print( f"{ASSISTANT_NAME} >", treated_text )
    else:
        GUI.setTextToDisplay( response )

loadPrint()#c

# =====================
# MAIN LOOP
# =====================
def chat():
    global conversation, treating_response, prompt, fast_called

    incognito = False
    private_history = []
    
    april_fools_rickroll()
    if AUDIO:
        Sound.playFile( CONFIRMATION_SOUND, False )
    # print( "called" )

    # conversation.append(
    #     {
    #         "role": "system",
    #         "content": f"{moment()}"
    #     }
    # )

    while True:
        # print( f"{incognito=}" )
        # print( "getting emails" )

        if WIFI:
            agent_email_thread = ThreadWithReturnValue( target=getEmail, args=( EMAIL, EMAIL_PASSWORD ), name="read emails" )
            agent_email_thread.start()

            user_email_thread = ThreadWithReturnValue( target=getEmail, args=( USER_EMAIL, PASSWORD ), name="read user emails" )
            user_email_thread.start()
        
        # print( "asking user" )
        treating_response.join()
        # sendNotification( "Attente de votre message", "Rika attend votre message, vous pouvez maintenant parler" )
        if not fast_called:
            if AUDIO:
                print( "Talk..." )
            else:
                print( "Write..." )
        Sound.waitForSoundTofinish()
        if fast_called:
            user_input = prompt
        else:
            user_input = getUserInput()
        # WIFI = hasWifiAccess()
        if WIFI:
            emails = agent_email_thread.join()
            user_emails = user_email_thread.join()
            for email in emails:
                if not incognito:
                    # print( "adding to regular conversation" )
                    with conversation_mutex:
                        conversation.append(
                            {
                                "role": "user",
                                "content": "Email reçu sur l'adresse de l'agent :\n\n" + json.dumps( email, indent=4 ),
                                "name": "getEmail tool"
                            }
                        )
                else:
                    # print( "adding to private conversation" )
                    private_history.append(
                        {
                            "role": "user",
                            "content": "Email reçu sur l'adresse de l'agent :\n\n" + json.dumps( email, indent=4 ),
                            "name": "getEmail tool"
                        }
                    )
            for email in user_emails:
                if not incognito:
                    # print( "adding to regular conversation" )
                    with conversation_mutex:
                        conversation.append(
                            {
                                "role": "user",
                                "content": "Email reçu sur l'adresse de l'utilisateur :\n\n" + json.dumps( email, indent=4 ),
                                "name": "getEmail tool"
                            }
                        )
                else:
                    # print( "adding to private conversation" )
                    private_history.append(
                        {
                            "role": "user",
                            "content": "Email reçu sur l'adresse de l'utilisateur :\n\n" + json.dumps( email, indent=4 ),
                            "name": "getEmail tool"
                        }
                    )
            if len( user_emails ) + len( emails ) != 0:
                if not incognito:
                    with conversation_mutex:
                        conversation.append(
                            {
                                "role": "system",
                                "content": f"Maintenant, fait ce que {USERNAME} t'a demandé de faire, en plus de lui résumer ses emails"
                            }
                        )
                else:
                    private_history.append(
                        {
                            "role": "system",
                            "content": f"Maintenant, fait ce que {USERNAME} t'a demandé de faire, en plus de lui résumer ses emails"
                        }
                    )

        if type( user_input ) == str:

            # print( f"{type( conversation )=}" )
            # print( f"{conversation=}" )
            if not incognito:
                # print( "adding to regular conversation", not incognito )
                with conversation_mutex:
                    conversation.append(
                        {
                            "role": "user",
                            "content": user_input,
                            "name": USERNAME
                        }
                    )
            else:
                # print( "adding to private conversation", incognito )
                private_history.append(
                    {
                        "role": "user",
                        "content": user_input,
                        "name": USERNAME
                    }
                )

            response = None
            # while True:
            print( "ask model for chatting (1)" )

            with conversation_mutex:
                tmp = conversation.copy()
            if incognito:
                print( "using private conversation" )
                tmp.extend( private_history )
            try:
                # response = Model.askModel( MAIN_MODEL, tmp, "high", MAX_RETRIES, Model.Verification.isJson )
                response = Model.askModel( tmp, Model.Verification.isJson )
            except NoResponseError as e:
                response = json.dumps(
                    {
                        "message": str( e ),
                        "tools": []
                    }
                )

            content = json.loads( response )
            
            try:
                _ = content["tools"]
            except KeyError:
                content["tools"] = []

            treating_response = threading.Thread( target=treatResponse, args=( content["message"], ), name="process model response" )
            treating_response.start()

            if not incognito:
                # print( "adding to regular conversation" )
                with conversation_mutex:
                    conversation.append(
                        {
                            "role": "assistant",
                            "content": response
                        }
                    )
            else:
                # print( "adding to private conversation" )
                private_history.append(
                    {
                        "role": "assistant",
                        "content": response
                    }
                )
            
            if fast_called and content["tools"] == []:
                treating_response.join()
                Sound.waitForSoundTofinish()
                log( "Use sleepSystem", "call 1", "info" )
                sleepSystem( True, AUDIO )
            # treated_text = treadTextResponse( content["message"] )
            
            # print( f"{ASSISTANT_NAME} >", treated_text )
            # GUI.setTextToDisplay( treated_text )
            # if AUDIO:
            #     treatAudioResponse( content["message"] )
            
            not_understand = False
            do_response = False
            responses = []
            try:
                while len( content["tools"] ) != 0:
                    responses = []
                    for tool in content["tools"]:
                        try:
                            params = tool["params"]
                            print( f"Using {tool["name"]} tool\n\n" )
                            log( "Using tool", tool, "info" )
                            if tool["name"] == "analyseOldImage":
                                result, do_response = analyseImage( params["source"], params["prompt"], False )
                            elif tool["name"] == "analyseNewImage":
                                result, do_response = analyseImage( params["source"], params["prompt"], True )
                            elif tool["name"] == "sendEmail":
                                if WIFI:
                                    result, do_response = sendEmail( params["receiver"], params["subject"], params["content"] )
                                else:
                                    result, do_response = f"Aucune connexion internet, impossible d'accéder à l'outil {tool["name"]}", True
                            elif tool["name"] == "getActiveURL":
                                result, do_response = getActiveURL()
                            elif tool["name"] == "fetchURLContent":
                                if WIFI:
                                    result, do_response = fetchURLContent( params["url"] )
                                else:
                                    result, do_response = f"Aucune connexion internet, impossible d'accéder à l'outil {tool["name"]}", True
                            elif tool["name"] == "openLink":
                                if WIFI:
                                    try:
                                        query = params["query"]
                                        result, do_response = openLink( query, False )
                                    except KeyError:
                                        query = params["link"]
                                        result, do_response = openLink( query, True )
                                else:
                                    result, do_response = f"Aucune connexion internet, impossible d'accéder à l'outil {tool["name"]}", True
                            elif tool["name"] == "getLocalisation":
                                if WIFI:
                                    result, do_response = getLocalisation()
                                else:
                                    result, do_response = f"Aucune connexion internet, impossible d'accéder à l'outil {tool["name"]}", True
                            elif tool["name"] == "getWeather":
                                if WIFI:
                                    result, do_response = getWeather()
                                else:
                                    result, do_response =f"Aucune connexion internet, impossible d'accéder à l'outil {tool["name"]}", True
                            elif tool["name"] == "getTime":
                                result, do_response = getTime()
                            elif tool["name"] == "createChart":
                                result, do_response = createChart( params["type"], params["title"], params["data"], params["x-axis-title"], params["y-axis-title"] )
                            elif tool["name"] == "createWidget":
                                if WIFI:
                                    result, do_response = createWidget( params["description"] )
                                else:
                                    result, do_response =f"Aucune connexion internet, impossible d'accéder à l'outil {tool["name"]}", True
                            elif tool["name"] == "startChrono":
                                result, do_response = startChrono()
                            elif tool["name"] == "stopChrono":
                                result, do_response = getChrono()
                            elif tool["name"] == "startTimer":
                                result, do_response = startTimer( params["message"], params["duration"] )
                            elif tool["name"] == "getRemainingTime":
                                result, do_response = getRemainingTimerTime()
                            elif tool["name"] == "openApp":
                                result, do_response = openApp( params["app"] )
                            elif tool["name"] == "doProtocol":
                                result, do_response = doProtocol( params["protocol"] )
                            elif tool["name"] == "playMusic":
                                if WIFI:
                                    # print( "ceci sera affiché" )
                                    # print( params )
                                    try:
                                        _ = params["volume"]
                                    except KeyError:
                                        params["volume"] = DEFAULT_VOLUME
                                    result, do_response = playMusic( params["search"], params["type"], params["device"], params["volume"] )
                                else:
                                    result, do_response = f"Aucune connexion internet, impossible d'accéder à l'outil {tool["name"]}", True
                            elif tool["name"] == "recognizeMusic":
                                if WIFI:
                                    result, do_response = recognizeMusic()
                                else:
                                    result, do_response = f"Aucune connexion internet, impossible d'accéder à l'outil {tool["name"]}", True
                            elif tool["name"] == "setMusicState":
                                if WIFI:
                                    result, do_response = setMusicState( params["state"] )
                                else:
                                    result, do_response = f"Aucune connexion internet, impossible d'accéder à l'outil {tool["name"]}", True
                            elif tool["name"] == "changeMusicTrack":
                                if WIFI:
                                    result, do_response = changeMusicTrack( params["target"] )
                                else:
                                    result, do_response = f"Aucune connexion internet, impossible d'accéder à l'outil {tool["name"]}", True
                            elif tool["name"] == "saveFile":
                                result, do_response = saveFile( params["name"], params["content"] )
                            elif tool["name"] == "getFileList":
                                result, do_response = getFileList()
                            elif tool["name"] == "getFileContent":
                                result, do_response = getFileContent( params["name"] )
                            elif tool["name"] == "modifyFileContent":
                                result, do_response = modifyFileContent( params["name"], params["content"] )
                            elif tool["name"] == "webSearch":
                                if WIFI:
                                    result, do_response = webSearch( params["query"] )
                                else:
                                    result, do_response = f"Aucune connexion internet, impossible d'accéder à l'outil {tool["name"]}", True
                            elif tool["name"] == "setIncognito":
                                incognito = params["value"]
                                if incognito:
                                    result = "Le mode incognito est activé"
                                    sendNotification( "Mode incognito : " + str( result ) )
                                else:
                                    with conversation_mutex:
                                        conversation.append(
                                            {
                                                "role": "system",
                                                "content": "... Conversation masquée ..."
                                            }
                                        )
                                    result = "Le mode incognito est désactivé"
                                    sendNotification( "Mode incognito : " + str( result ) )
                                    private_history = []
                                do_response = False
                            elif tool["name"] == "getIncognito":
                                if incognito:
                                    result = "Le mode incognito est activé"
                                else:
                                    result = "Le mode incognito est désactivé"
                                do_response = True
                            elif tool["name"] == "notUnderstand": # well agent doesn't know it exists, so it is useless for now
                                if not fast_called:
                                    not_understand = True
                                    break
                                else:
                                    treating_response.join()
                                    Sound.waitForSoundTofinish()
                                    log( "Use sleepSystem", "call 2", "info" )
                                    sleepSystem( True, AUDIO )
                            elif tool["name"] == "sleepSystem":
                                treating_response.join()
                                Sound.waitForSoundTofinish()
                                log( "Use sleepSystem", "call 3", "info" )
                                sleepSystem( True, AUDIO )
                            else:
                                result = f"No tool found for {tool["name"]}"
                            print( "tool use finished" )
                            
                            if not not_understand:
                                if type( result ) == str:
                                    to_append = {
                                        "role": "user",
                                        "content": result,
                                        "name": f"{tool["name"]} tool"
                                    }
                                elif type( result ) == dict:
                                    to_append = {
                                        "role": "user",
                                        "content": json.dumps( result ),
                                        "name": f"{tool["name"]} tool"
                                    }
                                else:
                                    to_append = {
                                        "role": "user",
                                        "content": str( result ),
                                        "name": f"{tool["name"]} tool"
                                    }
                                if not incognito:
                                    # print( "adding to regular conversation" )
                                    with conversation_mutex:
                                        conversation.append( to_append )
                                else:
                                    # print( "adding to private conversation" )
                                    private_history.append( to_append )
                            # print( f"{do_response=}, {responses=}" )
                            responses.append( do_response )
                        except Exception as e:
                            error_message = f"Erreur lors de l'utilisation de l'outil {tool['name']} : {type(e).__name__}: {e}"
                            print( error_message )
                            log( error_message, "tool error", "error" )
                            to_append = {
                                "role": "user",
                                "content": error_message,
                                "name": f"{tool['name']} tool"
                            }
                            if not incognito:
                                with conversation_mutex:
                                    conversation.append( to_append )
                            else:
                                private_history.append( to_append )
                            do_response = True
                            responses.append( do_response )
                    

                    for response in responses:
                        if response:
                            do_response = True
                            break
                    
                    if fast_called and not do_response:
                        treating_response.join()
                        Sound.waitForSoundTofinish()
                        log( "Use sleepSystem", "call 4", "info" )
                        sleepSystem( True, AUDIO )
                    # print( f"{do_response=}" )
                    if not_understand:
                        content["tools"] = []
                        break
                    if do_response:
                        treating_response.join()
                        
                        print( "ask model for chatting (2)" )
                        with conversation_mutex:
                            tmp = conversation.copy()
                        if incognito:
                            print( "using private conversation" )
                            tmp.extend( private_history )
                        try:
                            # response = Model.askModel( MAIN_MODEL, tmp, "high", MAX_RETRIES, Model.Verification.isJson )
                            response = Model.askModel( tmp, Model.Verification.isJson )
                        except NoResponseError as e:
                            response = json.dumps(
                                {
                                    "message": str( e ),
                                    "tools": []
                                }
                            )
                        content = json.loads( response )
                        try:
                            _ = content["tools"]
                        except KeyError:
                            content["tools"] = []
                        treating_response = threading.Thread( target=treatResponse, args=( content["message"], ), name="process model response" )
                        treating_response.start()
                        print( "append to convesation" )
                        if not incognito:
                            # print( "adding to regular conversation" )
                            with conversation_mutex:
                                conversation.append(
                                    {
                                        "role": "assistant",
                                        "content": response
                                    }
                                )
                        else:
                            # print( "adding to private conversation" )
                            private_history.append(
                                {
                                    "role": "assistant",
                                    "content": response
                                }
                            )
                        
                        if fast_called and content["tools"] == []:
                            treating_response.join()
                            Sound.waitForSoundTofinish()
                            log( "Use sleepSystem", "call 5", "info" )
                            sleepSystem( True, AUDIO )
                            
                        # treated_text = treadTextResponse( content["message"] )
                        # GUI.setTextToDisplay( treated_text )
                        # print( f"{ASSISTANT_NAME} >", treated_text )
                        # if AUDIO:
                        #     treatAudioResponse( content["message"] )
                    else:
                        break
            except KeyError:
                pass

loadPrint()#c

time.sleep( 0.5 )


# =====================
# START
# =====================
try:
    if __name__ == "__main__":
        # print( "" )
        # run_api.run()
        keyboard.add_hotkey( CALL_HOTKEY, toggleRika )
        check_audio_call.start()
        while True:
            # question = input( "...\n" )

            question = ""
            # if not AUDIO:
            #     question = "rika"
            #     # question = input( "...\n" )
            # else:
            # print( "..." )
            # question = Sound.listen()
            # print( question )
            # print( f"{called=}" )
            if called:
                try:
                    GUI.displayRika( True )
                    with conversation_mutex:
                        conversation = Json.read( CONVERSATION_PATH )
                        if SERVER_URL:
                            data = requests.get( f"{SERVER_URL}/{GET_CONVERSATION}" )
                            conversation = data.json()
                            del data
                        
                        while len( conversation ) < 2:
                            conversation.append( 0 )

                        conversation[0] = {
                            "role": "system",
                            "name": "instructions",
                            "content": base_message
                        }

                        with open( USERNOTE_DIRECTORY, "r", encoding="utf-8" ) as f:
                            user_note = f.read()

                        conversation[1] = {
                            "role": "user",
                            "name": USERNAME,
                            "content": user_note
                        }

                    chat()
                except ExitAgent:
                    GUI.displayRika( False )
                    print( "Zzz..." )
            time.sleep( 2 )


except KeyboardInterrupt:
    GUI.quitGUI()
    Json.write( conversation, CONVERSATION_PATH )
    # Sauvegarde brute pour debug
    for message in conversation:
        if message["role"] == "assistant":
            message["content"] = json.loads( message["content"] )
    Json.write( conversation, f"{DEBUG_PATH}conversation-debug.json" )


    # Affichage formaté dans la console
    print( "\n📝 Debug conversation ( KeyboardInterrupt )\n" )
    for i, message in enumerate( conversation, start=1 ):
        role = message.get( "role", "unknown" )
        name = message.get( "name", '' )
        content = message.get( "content", '' )

        print( f"--- Message {i} ---" )
        if name:
            print( f"Name : {name}" )
        if isinstance( content, str ):
            print( f"Content : {content}" )
        else:
            # Si content est déjà un dict ou JSON
            print( f"Content : {json.dumps( content, ensure_ascii=False, indent=2 )}" )
        print( "--------------------\n" )