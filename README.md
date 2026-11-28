# Rika

Rika est un assistant IA personnel pour Windows. Elle combine reconnaissance vocale,
synthese vocale, modeles locaux ou distants, automatisation du bureau, email,
Spotify et une interface graphique animee.

## Fonctionnalites

- Activation vocale par nom ou raccourci clavier configurable
- Entrée texte et conversation orale
- Gestion du temps, de la date, de la météo et de la localisation
- Capture et analyse d'écrans ou de la webcam
- Recherche web et reconnaissance musicale
- Lecture de musique et controle de Spotify
- Ouverture d'applications, de fichiers et de liens
- Lecture et envoi d'e-mails
- Execution de protocoles personnalisés
- Sauvegarde de fichiers et creation de diagrammes
- Memoire conversationnelle locale
- Interface Pygame transparente et toujours au premier plan

## Prérequis

- Windows
- Python 3.12 recommande
- Microphone et haut-parleurs
- [FFmpeg](https://ffmpeg.org/)
- [OmniRoute](https://github.com/diegosouzapw/OmniRoute)
- [Ollama](https://ollama.com/) si les modèles locaux sont utilisés
- Comptes ou clés optionnels selon les fonctionnalités : Groq/OmniRoute,
  Spotify, Gmail et Shazam

Rika utilise aussi plusieurs composants Windows, notamment Win32, Pyaudio,
Pyaudiowpatch et Keyboard. Certaines fonctionnalités peuvent donc ne pas être
disponibles sur macOS ou Linux.

## Installation

Depuis le dossier du projet :

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python setup.py
```

Le script `setup.py` installe FFmpeg avec WinGet lorsqu'il est disponible,
prepare les dossiers et les fichiers JSON par défaut, puis demande les données
de configuration suivantes :

- votre nom et adresse e-mail
- le nom de l'assistant
- les noms vocaux d'activation
- la clé API OmniRoute
- les identifiants e-mail, si utilisés
- les identifiants Spotify, si utilisés

Installez ensuite OmniRoute :

```powershell
npm install -g omniroute
```

Puis configurez sa clé API dans le parametre `api.api-key` de `settings.json`.

## Configuration

Les principaux paramètres sont stockés dans `settings.json` :

| Paramètre | Description |
| --- | --- |
| `assistant-name` | Nom affiche de l'assistant |
| `call.names` | Variantes vocales reconnues comme activation |
| `call.hotkey` | Raccourci clavier par défaut |
| `audio.voice` | Voix Edge TTS |
| `audio.voice-volume` | Volume de la voix |
| `gui.color` | Couleur RVB utilisée par l'interface |
| `gui.font` | Police Pygame |
| `gui.communication-port` | Port local de communication |
| `email` | Informations SMTP/IMAP |
| `spotify-player` | Identifiants Spotify |
| `api` | Configuration de l'API OmniRoute |

Les données configurables sont également réparties entre :

- `assets/contacts.json` : contacts
- `assets/playlists.json` : playlists personnalisées
- `assets/protocols/protocols.json` : commandes personnelles
- `assets/usernote.txt` : informations conservées pour l'assistant
- `assets/conversation.json` : état de la conversation

## Lancement

Dans un terminal Windows :

```powershell
python Rika.py
```

Puis démarrez l'interface séparée dans un autre terminal :

```powershell
python gui.py
```

L'interface doit se connecter au noyau par le port défini dans
`settings.json` (`gui.communication-port`).

## Utilisation

- Prononcez une variante du nom Rika, ou utilisez `Ctrl+Alt+R`
- Utilisez l'entrée clavier intégrée à l'interface si le mode écrit est activé
- Dites « au revoir » ou demandez la mise en veille pour arrêter une
  interaction
- Modifiez `settings.json` pour personnaliser la voix, les noms d'appel,
  le raccourci, le volume ou les couleurs

La configuration de l'entrée clavier peut être limitée aux applications
autorisées par Windows.

## Architecture

```text
Rika.py
├── reconnaissance et synthese vocales
├── appels aux modèles IA
├── outils système, web, email et Spotify
├── captures écran/webcam
└── serveur TCP vers l'interface

gui.py
├── affichage Pygame
├── overlay transparent
├── animations
└── entrée texte
```

Le noyau et l'interface communiquent par sockets sur localhost.

### Pipeline vocal simplifié

```text
Microphone
  -> reconnaissance vocale
  -> modèle IA
  -> outils ou réponse
  -> synthese vocale
```

## Structure du projet

```text
Rika/
├── Rika.py                 # noyau de l'assistant
├── gui.py                  # interface graphique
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

`settings.json` peut contenir des clés API, mots de passe d'application et
tokens. Ne partagez jamais ce fichier et ne publiez pas ses valeurs dans les
issues ou copies d'écrans.

Avant toute modification du dépôt, vérifiez que les informations personnelles
et les identifiants ne sont pas suivis par Git :

```powershell
git status
git diff
```

Rika peut exécuter des commandes et actions sur le système. Utilisez uniquement
des protocoles dont vous maîtrisez le contenu.

## Diagnostic

En cas de problème, relevez :

- la description du bug
- les étapes de reproduction
- la sortie des deux terminaux
- les fichiers utiles dans `debug/`

Avant d'envoyer les journaux, supprimez les données personnelles de
`settings.json`, `assets/conversation.json`, `debug/` et du texte transmis au
modèle. Attention : la conversation peut contenir des données sensibles.

## Licence

Rika est distribué sous une licence d'utilisation personnelle et
non commerciale. Consultez [LICENCE.md](LICENCE.md).

## Auteur

Développé par Vincent Tuê Minh Boucher © 2026
