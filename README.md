# Rika

Rika est un assistant IA personnel pour Windows. Elle combine activation
vocale, entrée texte, synthèse vocale Edge TTS, reconnaissance de paroles,
modèles distants via OmniRoute, analyse d'images locale, automatisation du
bureau, e-mail, Spotify et une interface Pygame animée.

## Fonctionnalités

- Activation par variantes du nom prononcé ou par raccourci clavier
- Conversations vocales via OpenAI Whisper local, speech-recognition ou saisie texte
- Gestion de l'heure, de la date, des minuteurs, des chronomètres et de la météo
- Capture et analyse de l'écran ou de la webcam avec Ollama
- Recherche web DuckDuckGo avec visite et synthèse des pages
- Reconnaissance musicale avec Shazam
- Lecture et contrôle de Spotify
- Ouverture d'applications, fichiers et liens
- Lecture et envoi d'e-mails via IMAP/SMTP
- Exécution de protocoles personnalisés
- Sauvegarde et modification de fichiers
- Création de diagrammes, chronomètres, minuteurs et widgets
- Mode incognito et mémoire conversationnelle locale
- Interface Pygame transparente, survolante et toujours au premier plan
- Notifications Windows facultatives

## Prérequis

- Windows
- Python 3.12 recommandé
- Microphone et haut-parleurs
- [FFmpeg](https://ffmpeg.org/)
- [OmniRoute](https://github.com/diegosouzapw/OmniRoute)
- [Ollama](https://ollama.com/) pour l'analyse locale d'images
- Comptes ou identifiants optionnels : Spotify, Gmail/IMAP ou autre messagerie

Rika utilise notamment Win32, PyAudio/Pyaudiowpatch, Pynput, Pygame,
speech-recognition, `openai-whisper`, Keyboard et Tkinter. Certaines fonctions
sont donc spécifiques à Windows.

## Installation

Depuis le dossier du projet :

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python setup.py
```

Le script `setup.py` tente d'installer FFmpeg avec WinGet, crée les dossiers
nécessaires et les fichiers JSON par défaut, puis demande notamment :

- le nom de l'utilisateur et son adresse e-mail
- le nom de l'assistant
- les variantes vocales d'activation
- la clé API OmniRoute
- les identifiants e-mail, si utilisés
- les identifiants Spotify, si utilisés

Installez ensuite OmniRoute :

```powershell
npm install -g omniroute
```

Configurez ensuite sa clé API dans `settings.json`, avec la clé attendue par
votre instance OmniRoute :

```json
{
  "api": {
    "api-key": "VOTRE_CLE",
    "max-api-retries": 10
  }
}
```

Le noyau se connecte à OmniRoute sur :

```text
http://localhost:20128/v1/chat/completions
```

Les requêtes utilisent le modèle `auto`.

La transcription vocale utilise le paquet Python
[`openai-whisper`](https://pypi.org/project/openai-whisper/) localement, avec
le modèle multilingue `base`. Le modèle est téléchargé au premier usage;
FFmpeg doit être installé et accessible dans le `PATH`.

## Configuration

Les principaux paramètres sont stockés dans `settings.json` :

| Paramètre | Description |
| --- | --- |
| `assistant-name` | Nom affiché de l'assistant |
| `call.names` | Variantes vocales reconnues comme activation |
| `call.hotkey` | Raccourci clavier, `Ctrl+Alt+R` par défaut |
| `audio.audio` | Active ou désactive les entrées/sorties vocales |
| `audio.voice` | Voix Edge TTS |
| `audio.voice-volume` | Volume de la synthèse vocale |
| `audio.listen-time-limit` | Durée maximale d'écoute |
| `gui.color` | Couleur RGB utilisée par l'interface |
| `gui.font` | Police Pygame |
| `gui.communication-port` | Port local entre le noyau et l'interface |
| `gui.notifications` | Active les notifications Windows |
| `email` | Informations SMTP/IMAP |
| `spotify-player` | Identifiants et appareil Spotify |
| `server.url` | URL facultative pour conserver la conversation sur un serveur |
| `api` | Configuration OmniRoute |

Après une installation ou une modification, vérifiez aussi les sections
`directories`, `reset-protocol-name` et `spotify-player`.

Les données configurables sont réparties entre :

- `assets/contacts.json` : contacts et relations
- `assets/playlists.json` : playlists personnalisées
- `assets/protocols/protocols.json` : commandes personnelles
- `assets/usernote.txt` : informations conservées pour l'assistant
- `assets/conversation.json` : historique conversationnel

## Lancement

Démarrez d'abord OmniRoute et Ollama si les fonctions correspondantes sont
utilisées.

Dans un premier terminal Windows, lancez le noyau :

```powershell
python Rika.py
```

Dans un second terminal, lancez l'interface :

```powershell
python gui.py
```

Important : `Rika.py` crée immédiatement un serveur TCP et attend la
connexion de `gui.py`. Conservez les deux processus ouverts pendant
l'utilisation.

Le noyau écoute sur `0.0.0.0` avec le port défini par
`gui.communication-port`. Pour éviter tout conflit, les deux côtés doivent
utiliser exactement la même valeur. Le port par défaut du dépôt est `5437`.
`setup.py` doit aussi être vérifié après configuration si vous utilisez une
nouvelle installation, car sa valeur locale peut différer d'une configuration
existante.

## Utilisation

- Prononcez une variante du nom configurée, ou utilisez `Ctrl+Alt+R`
- Utilisez l'entrée texte intégrée à l'interface lorsque `audio.audio` vaut
  `false`
- Demandez à Rika de mettre le système en veille ou dites « au revoir » pour
  terminer une interaction
- Activez ou désactivez le mode incognito par demande vocale ou texte
- Modifiez `settings.json` pour personnaliser les noms d'appel, la voix, le
  raccourci, le volume, les couleurs ou les notifications

## Modèles et outils

Les réponses principales sont demandées à OmniRoute avec `model: "auto"`.
Les réponses doivent respecter un format JSON attendu par le noyau. Rika peut
ensuite exécuter des outils internes et demander une nouvelle réponse pour
résumer le résultat.

Ollama est utilisé pour analyser les captures d'écran et les images de webcam.
Le modèle de vision par défaut dans `Rika.py` est `qwen3.6`.

Le projet prend notamment en charge :

`analyseNewImage`, `analyseOldImage`, `sendEmail`, `openLink`,
`getLocalisation`, `getWeather`, `getTime`, `createChart`, `createWidget`,
`startChrono`, `stopChrono`, `startTimer`, `getRemainingTime`, `openApp`,
`doProtocol`, `playMusic`, `recognizeMusic`, `setMusicState`,
`changeMusicTrack`, `saveFile`, `getFileList`, `getFileContent`,
`modifyFileContent`, `webSearch`, `setIncognito`, `getIncognito`,
`sleepSystem` et `notUnderstand`.

## Architecture

```text
Rika.py
├── serveur TCP local vers l'interface
├── reconnaissance et synthèse vocales
├── appels OmniRoute
├── mémoire conversationnelle
├── analyse d'images via Ollama
└── outils système, web, e-mail et Spotify

gui.py
├── interface Pygame plein écran
├── affichage transparent
├── overlay toujours au premier plan
├── animations
└── entrée texte
```

### Communication

```text
OmniRoute/API IA
      ↑
Rika.py <-- socket TCP localhost --> gui.py
      |
      ├── Microphone / Edge TTS
      ├── E-mail / Spotify / Web
      ├── Écran / Webcam / Ollama
      └── Applications / fichiers / protocoles
```

## Structure du projet

```text
Rika/
├── Rika.py                 # noyau de l'assistant
├── gui.py                  # interface graphique Pygame
├── setup.py                # configuration initiale
├── settings.json           # configuration locale
├── requirements.txt        # dépendances Python
├── assets/
│   ├── contacts.json
│   ├── conversation.json
│   ├── playlists.json
│   ├── protocols/
│   ├── gui/
│   └── default/
├── cache/                  # captures et fichiers temporaires
└── debug/                  # journaux de diagnostic
```

## Sécurité des données

`settings.json` peut contenir des clés API, mots de passe d'application,
tokens Spotify ou identifiants e-mail. Ne partagez jamais ce fichier, ne
publiez pas ses valeurs dans une issue et vérifiez qu'il n'est pas suivi par
Git :

```powershell
git status
git diff
```

Rika peut ouvrir des applications, lire ou modifier des fichiers, envoyer des
e-mails et exécuter des protocoles. Utilisez uniquement des protocoles dont
vous maîtrisez le contenu.

## Diagnostic

En cas de problème, relevez :

- la description du bug
- les étapes de reproduction
- la sortie des terminaux `Rika.py` et `gui.py`
- les journaux utiles dans `debug/`

Avant de partager un journal, retirez les données personnelles présentes dans
`settings.json`, `assets/conversation.json`, `assets/usernote.txt` et
`debug/`. Les conversations peuvent contenir des informations sensibles.

## Licence

Rika est distribué sous une licence d'utilisation personnelle et
non commerciale. Consultez [LICENCE.md](LICENCE.md).

## Auteur

Développé par Vincent Tuê Minh Boucher © 2026
