# Rika

Rika is a voice assistant with a real-time graphical overlay, written in Python.

- Speech recognition (SpeechRecognition + Whisper) and speech synthesis (Edge TTS)
- Language models through [OmniRoute](https://github.com/diegosouzapw/OmniRoute) and Ollama
- Tools: weather, location, time/timers, web search, e-mail, files, applications, charts, widgets, music recognition, Spotify
- Qt 6 (PySide6) graphical overlay and chart windows, talking to the core over a local authenticated socket

> French version: [README.fr.md](README.fr.md)

## Requirements

| | Windows | Linux |
|---|---|---|
| Python | 3.12 (managed by `uv`) | 3.12 (managed by `uv`) |
| Audio | ffmpeg | ffmpeg, PortAudio (`libportaudio2`) |
| Models | [OmniRoute](https://github.com/diegosouzapw/OmniRoute) (`npm install -g omniroute`), [Ollama](https://ollama.com) for vision | same |
| GUI | Qt 6 (PySide6): transparent always-on-top overlay | same (needs a compositing window manager; X11 or XWayland recommended) |

## Installation

### From the packages (recommended)

Download the package for your system from the [releases](https://github.com/Vinada9952/Rika/releases):

```bash
sudo apt install ./rika_1.0.0_amd64.deb      # Debian / Ubuntu (amd64 and arm64)
sudo dnf install ./rika-1.0.0.x86_64.rpm     # Fedora
# Windows: run Rika-1.0.0-x64.msi
```

Then initialise your settings once:

```bash
rika setup
```

### From the sources

```bash
git clone https://github.com/Vinada9952/Rika.git && cd Rika
./setup/install.sh --system-deps  # Linux (add --system-deps to install ffmpeg/PortAudio with apt or dnf)
setup\install.bat                 # Windows
```

The installers clone the repository (unless run from a checkout), create the environment with `uv sync` and run `rika setup`.

## Repository layout

```text
Rika.py        entry point: version + command line (`python Rika.py`, or `rika` once installed)
setup/         installation, build and packaging (install.*, build.*, scripts/, packaging/)
src/rika/      the assistant: core modules, tools/ (assistant tools), ui/ (everything Qt: overlay, charts, socket bridge)
assets/ docs/ examples/ tests/
```

## Usage

```bash
rika              # start the assistant (also: python Rika.py, uv run rika)
rika setup        # install and initialise (--help for options)
rika settings     # change name, e-mail, API key, voice, hotkey, GUI colours
rika gui          # GUI only (normally started automatically)
rika server       # optional conversation synchronisation server
rika version
```

- Talk to Rika by saying her name (default **Rika**) or press the hotkey (default `ctrl+alt+r`).
- Say "goodbye" or ask for sleep mode to stop the conversation.
- With the keyboard input active, typing is captured by the assistant, not by other applications.

## Where are my files?

| System | Data directory |
|---|---|
| Linux | `~/.config/rika` |
| Windows | `%APPDATA%\Rika` |
| any | `RIKA_HOME` environment variable |
| portable | the current directory, if it contains a `settings.json` |

See [docs/configuration.md](docs/configuration.md).

## Development

```bash
uv sync --group dev         # on Linux, install portaudio19-dev first
uv run pytest -q            # tests
uv run ruff check Rika.py src tests setup
uv run rika                 # run from the sources
```

Architecture: [docs/architecture.md](docs/architecture.md) · Development guide: [docs/development.md](docs/development.md) · Packaging and releases: [docs/packaging.md](docs/packaging.md) · Security: [docs/security.md](docs/security.md).

## Building packages

```bash
./setup/build.sh            # Linux: Nuitka build, then .deb and .rpm in dist/
setup\build.bat             # Windows: Nuitka build, then .msi in dist\
```

GitHub Actions builds and publishes them when a `vX.Y.Z` tag is pushed (see [docs/packaging.md](docs/packaging.md)).

## Limitations

- On Linux the overlay needs a compositor; on Wayland, always-on-top and the global keyboard capture of the text input may be restricted by the compositor (run with `QT_QPA_PLATFORM=xcb` to use XWayland).
- Whisper can be slow without a GPU.
- The assistant can run actions requested through the language model (widgets run generated Python code): read [docs/security.md](docs/security.md).

## Troubleshooting

Send the content of the `debug` folder and `conversation.json` with a bug description and reproduction steps. **They contain your conversation history: remove sensitive data first.**

## License

See [LICENCE.md](LICENCE.md).

## Author

Original project by Vincent Tuê Minh Boucher. Packaging and refactoring by yolezz.
