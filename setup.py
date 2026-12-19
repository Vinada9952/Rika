import os
os.system( "pip install -r requirements.txt" )
import json
import speech_recognition as sr

os.system( "winget install ffmpeg" )
print( "please install omniroute with npm install -g omniroute" )

def listen( language: str = "fr-FR" ):
        r = sr.Recognizer()
        with sr.Microphone() as source:
            try:
                r.adjust_for_ambient_noise( 1 )
            except AssertionError:
                pass
            # r.adjust_for_ambient_noise( 1 )
            audio_data = r.listen( source=source, phrase_time_limit=10 )
        try:
            text = r.recognize_google( audio_data, language=language )
            text = str( text )
            return text
        except sr.UnknownValueError:
            return -1
        except sr.RequestError:
            return -2

class Json:
    def write( informations: dict, json_name: str ):
        json_object = json.dumps( informations, indent=4 )
        with open( json_name, 'w', encoding="utf-8" ) as outfile:
            outfile.write( json_object )
    def read( json_name: str ):
        with open( json_name, 'r', encoding="utf-8" ) as infile:
            informations = json.load( infile )
        return informations

os.makedirs( "./cache", exist_ok=True )
os.makedirs( "./cache/screenshots", exist_ok=True )
os.makedirs( "./assets/protocols/", exist_ok=True )
os.makedirs( "./debug", exist_ok=True )
Json.write(
    [
        {
            "name": "Rick",
            "command": "curl ASCII.live/rick",        
            "description": "Un petit rickroll"
        }
    ],
    "./assets/protocols/protocols.json"
)
Json.write(
    [
        {
            "name": "Exemple 1",
            "email": "exemple1@gmail.com",
            "phone": [123, 456, 7890],
            "relation": "cousin",
            "language": "Français"
        },
        {
            "name": "Exemple 2",
            "email": "exemple2@gmail.com",
            "phone": None,
            "relation": "ami",
            "language": "English"
        }
    ],
    "./assets/contacts.json"
)
Json.write( [0, 0], "./assets/conversation.json" )
Json.write(
    [
        {
            "name": "my mcdonalds order",
            "type": "playlist",
            "description": "Some funny playlist"
        }
    ],
    "./assets/playlists.json"
)

with open( "./assets/usernote.txt", 'w' ) as f:
    f.write( "" )

api_key = input( "Clé API omniroute (Vous pouvez la configurer en lançant/installant omniroute https://github.com/diegosouzapw/OmniRoute/npm install omniroute) : " )
name = input( "Votre nom : " )
user = input( "Votre email : " )

def getYesNoInput( prompt, not_valid_msg, choices ):
    while True:
        ask = input( prompt )
        if ask.lower() in choices:
            return ask
        else:
            print( not_valid_msg )

ask = getYesNoInput( "Voulez vous modifier le nom de l'agent ? (o/n) : ", "choix invalide", ['o', 'n'] )

if ask == 'o':
    assistant_name = input( "Nom de l'agent : " )
    call_names = []
    calibration = 0
    while True:
        print( "Dites le nom de l'agent dans votre microphone..." )
        listened = listen()
        print( "patientez..." )
        if listened not in call_names:
            call_names.append( listened )
        else:
            calibration += 1
        if calibration == 5:
            break
else:
    assistant_name = "Rika"
    call_names = [
        "ikea",
        "reka",
        "rica",
        "richard",
        "fr\u00e9quence",
        "rika",
        "précaire",
        "érika",
        "erika",
        "requin",
        "rita",
        "ricardo",
        "carte",
        "ria",
        "récarme",
        "Grécia",
        "cartes",
        "krika",
        "réca",
        "réka",
        "reca",
        "regarde",
        "rivière",
        "rik",
        "recap",
        "riga",
        "richelieu",
        "robert",
        "ricard",
        "lucas"
    ]

ask = getYesNoInput( "Voulez vous utiliser un modèle Whisper ? (o/n) : ", "choix invalide", ['o', 'n'] )
if ask == 'o':
    whisper_model = getYesNoInput(
        """Choisissez un modèle Whisper :
0. aucun
1. tiny
2. base
3. small
4. medium
5. large
6. turbo
> """,
        "choix invalide",
        ['0', '1', '2', '3', '4', '5', '6']
    )
    if whisper_model == '0':
        whisper_model = None
    elif whisper_model == '1':
        whisper_model = "tiny"
    elif whisper_model == '2':
        whisper_model = "base"
    elif whisper_model == '3':
        whisper_model = "small"
    elif whisper_model == '4':
        whisper_model = "medium"
    elif whisper_model == '5':
        whisper_model = "large"
    elif whisper_model == '6':
        whisper_model = "turbo"

    ask = getYesNoInput( "Voulez-vous utiliser faster whisper au lieu de whisper ? (o/n) : ", "choix invalide", ['o', 'n'] )
    if ask == 'o':
        whisper_model = "fw-" + whisper_model
else:
    whisper_model = None

ask = getYesNoInput( "Voulez vous mettre un email pour l'agent ? (o/n) : ", "choix invalide", ['o', 'n'] )
if ask.lower() == 'o':
    email = input( "Email de L'agent : " )
    pwd = input( "Mot de passe de l'agent pour l'email (https://myaccount.google.com/apppasswords)" )
    user_pwd = input( "Mot de passe de votre email pour l'agent (https://myaccount.google.com/apppasswords)" )
else:
    email = "No Email Available"
    pwd = "No Email Available"
    user_pwd = "No Email Available"

ask = getYesNoInput( "Voulez vous autoriser l'accès à spotify ? (o/n) : ", "choix invalide", ['o', 'n'] )
if ask == 'o':
    spotify_id = input( "client ID (https://developer.spotify.com/dashboard) : " )
    spotify_secret = input( "client secret (https://developer.spotify.com/dashboard) : " )
else:
    spotify_id = None
    spotify_secret = None

base_settings = {
    "assistant-name": assistant_name,
    "api": {
        "api-key": api_key,
        "max-api-retries": 10
    },
    "call": {
        "names": call_names,
        "hotkey": "ctrl+alt+r"
    },
    "audio": {
        "audio": True,
        "audio-duration-threshold": 15,
        "voice": "fr-CA-SylvieNeural",
        "listen-time-limit": 20,
        "confirmation-sound": "./assets/default/rescopicsound-ui-alert-menu-modern-interface-confirm-small-230482.mp3",
        "voice-volume": 1,
        "whisper-model": whisper_model
    },
    "directories": {
        "cache": {
            "screenshots": "./cache/screenshots/",
            "cache": "./cache/",
            "webcam": "./cache/captured.jpg",
            "log": "./cache/log.json",
            "widgets": "./cache/widget.py"
        },
        "debug": "./debug/",
        "assets": {
            "protocols": "./assets/protocols/protocols.json",
            "contacts": "./assets/contacts.json",
            "playlists": "./assets/playlists.json",
            "usernote": "./assets/usernote.txt",
            "conversation": "./assets/conversation.json"
        },
        "apps-path": {
            "get-env":[
                {
                    "key": "ProgramFiles",
                    "default": "C:/Program Files"
                },
                {
                    "key": "ProgramFiles(x86)",
                    "default": "C:/Program Files (x86)"
                }
            ],
            "expand-user": [
                "~/AppData/Local",
                "~/AppData/Roaming",
                "~/Desktop",
                "~/Documents"
            ],
            "normal": [
                "C:/XboxGames"
            ]
        }
    },
    "email": {
        "smtp": {
            "server": "smtp.gmail.com",
            "port": 587
        },
        "user-email": {
            "name": name,
            "email": user,
            "pwd": user_pwd
        },
        "agent-email": {
            "email": email,
            "pwd": pwd
        }
    },
    "server": {
        "url": None,
        "set-conversation": "setConversation",
        "get-conversation": "getConversation",
        "omniroute": "http://localhost:20128"
    },
    "gui":{
        "color": [ 3, 232, 252 ],
        "font": "./assets/gui/Nasalization Rg.otf",
        "communication-port": 6789,
        "notifications": True
    },
    "reset-protocol-name": "Mémoire Saturée",
    "spotify-player": {
        "client-id": spotify_id,
        "client-secret": spotify_secret,
        "default-device": "Computer",
        "available-devices": [
            "Computer",
            "Smartphone",
            "Speaker",
            "Tablet"
        ],
        "default-spotify-volume": 70
    }
}

# ALL DEVICES TYPES:
# COMPUTER     = "Computer"    (Ordinateur)
# SMARTPHONE   = "Smartphone"  (Téléphone)
# TABLET       = "Tablet"      (Tablette)
# SPEAKER      = "Speaker"     (Enceinte connectée)
# TV           = "TV"          (Télévision )
# AVR          = "AVR"         (Ampli home cinéma)
# STB          = "STB"         (Décodeur / Set-top box)
# AUDIO_DONGLE = "AudioDongle" Clé audio Spotify
# GAME_CONSOLE = "GameConsole" (Console de jeu vidéo)
# CAST_AUDIO   = "CastAudio"   (Google Cast audio)
# CAST_VIDEO   = "CastVideo"   (Google Cast vidéo)
# AUTOMOBILE   = "Automobile"  (Voiture)

Json.write( base_settings, "./settings.json" )