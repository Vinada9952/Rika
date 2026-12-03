# Architecture

Rika is a Python package (`src/rika`, entry point `Rika.py`) made of two processes:

```
┌────────────── core (rika / rika run) ──────────────┐      ┌──── GUI (rika gui) ────┐
│ voice_call → chat → tools/*  ──► model (OmniRoute)  │ TCP  │ Qt 6 overlay           │
│ audio/*  responses  sync       ui/bridge ◄──────────┼──────┤ ui/overlay/            │
└─────────────────────────────────────────────────────┘ 127.0.0.1 + token └───────────┘
```

The core spawns the GUI itself. They exchange one JSON message per line; the GUI authenticates with a token stored in `<data dir>/runtime/gui.token` (see `ui/protocol.py`).

## Modules

| Module | Role |
|---|---|
| `Rika.py` (repository root) | version and command line (`run`, `setup`, `settings`, `gui`, `server`, `version`) |
| `app` | startup, main loop waiting for a call, shutdown dump |
| `bootstrap` | cache cleanup, audio mixer, network check, Spotify, application scan |
| `config` | reads `settings.json`, exposes constants (`CACHE_PATH`, `VOICE`...) |
| `paths` | data directory vs bundled assets, path resolution |
| `state` | mutable runtime state shared across modules (`called`, `conversation`, `WIFI`...) |
| `ui/bridge`, `ui/protocol` | socket server (core side), authentication, line framing |
| `ui/overlay/` | Qt 6 overlay: `window` (painting and animation loop), `sprites`, `video`, `textinput`, `client` (socket) |
| `ui/legacy_overlay_pygame.py` | former pygame overlay, unused (kept for reference) |
| `ui/charts/` | Qt 6 chart windows: `model` (pure calculations), `charts` (QPainter drawing), `window`; opened by `tools/charts` through `rika chart` |
| `voice_call`, `chat`, `responses` | wake word / hotkey, conversation loop with tool dispatch, text and speech output |
| `model`, `prompts` | calls to the model router, system prompt |
| `audio/sound`, `audio/capture` | speech synthesis, microphone / loopback recording |
| `audio/player`, `audio/server` | playback through Qt Multimedia, in a dedicated `rika audio` process driven with JSON lines |
| `tools/*` | assistant tools: apps, charts, email, files, location, music, protocols, time, vision, weather, web, widget |
| `integrations/spotify` | Spotify Web API wrapper |
| `system/*` | installed applications discovery, OmniRoute launcher |
| `compat/*` | Windows / Linux differences: `audio`, `hotkeys`, `process` |
| `setup_wizard`, `settings_editor`, `calibration` | `rika setup`, `rika settings`, wake-word calibration |
| `server` | optional conversation synchronisation server (Flask) |
| `sync` | client of that server |

## Design notes

- Shared variables that functions used to rebind with `global` live in `rika.state` and are accessed as `state.<name>`.
- Import-time side effects of the former script (starting threads, contacting the network, deleting cache files) moved to `bootstrap.init_runtime()`.
- `config` still reads `settings.json` at import; tests set `RIKA_HOME` first (see `tests/conftest.py`).
- The core never imports Qt: the overlay, every chart and the audio player run in their own processes.
- Platform differences are isolated in `rika.compat`; code outside it never tests `sys.platform` except for Windows-only GUI features (`IS_WINDOWS`).
