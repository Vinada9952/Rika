# Rika

Assistant vocal avec interface graphique temps réel, écrit en Python : reconnaissance vocale, modèles IA (OmniRoute, Ollama), synthèse vocale, Spotify, météo, e-mails, fichiers, diagrammes, widgets…

## Installation

**Paquets** (releases GitHub) : `.deb` (Debian/Ubuntu, amd64 et arm64), `.rpm` (Fedora), `.msi` (Windows), puis `rika setup`.

**Paquets en local** : `./setup/build.sh` (Linux, crée `.deb` et `.rpm`) ou `setup\build.bat` (Windows, crée `.msi`), dans `dist/`.

**Depuis les sources** : `./setup/install.sh --system-deps` (Linux) ou `setup\install.bat` (Windows). Le script clone le dépôt, crée l'environnement avec `uv sync` et lance `rika setup`.

## Organisation du dépôt

```text
Rika.py        point d'entrée : version + ligne de commande
setup/         installation, compilation et paquets (install.*, build.*, scripts/, packaging/)
src/rika/      l'assistant : cœur, tools/ (outils de l'assistant), ui/ (tout le Qt : overlay, diagrammes, pont socket)
assets/ docs/ examples/ tests/
```

## Utilisation

```bash
rika            # démarre l'assistant (ou : python Rika.py)
rika setup      # installation et initialisation
rika settings   # modifier les réglages
rika gui        # interface seule
rika server     # serveur de synchronisation de conversation (optionnel)
```

- Pour lui parler : dire son nom (par défaut **Rika**) ou utiliser `ctrl+alt+r`.
- Pour arrêter : dire « au revoir » ou demander la mise en veille.

## Fichiers utilisateur

Linux : `~/.config/rika` · Windows : `%APPDATA%\Rika` · variable `RIKA_HOME` · ou le dossier courant s'il contient un `settings.json`.

## Limites

- L'interface est en Qt 6 (PySide6). Sous Linux, un compositeur est nécessaire ; sous Wayland, « toujours au premier plan » et la saisie clavier globale dépendent du compositeur (`QT_QPA_PLATFORM=xcb` pour passer par XWayland).
- Les widgets exécutent du code Python généré par le modèle : lire [docs/security.md](docs/security.md).

## Dépannage

Envoyer le contenu du dossier `debug` et `conversation.json` (ils contiennent l'historique de vos conversations), avec la description du bug et les étapes pour le reproduire.

## Auteur

Projet original de Vincent Tuê Minh Boucher. Packaging et refonte : yolezz.
