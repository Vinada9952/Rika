# Development

```bash
uv sync --group dev          # Linux: sudo apt install portaudio19-dev libegl1 libgl1 libxkbcommon0 libxcb-cursor0 first
uv run pytest -q
uv run ruff check Rika.py src tests setup
uv run rika setup            # creates settings.json in the data directory
uv run rika
```

Use `RIKA_HOME=/tmp/rika-dev` to keep a development configuration apart from your real one.

## Tests

`tests/conftest.py` creates a temporary data directory and settings before `rika.config` is imported, and stubs `pyaudio` when the system libraries are missing. Tests cover paths, JSON IO, file tool confinement, GUI protocol and bridge, hotkeys, command parsing, application discovery, setup wizard, server, widget dependency validation and packaging consistency.

Qt tests run offscreen (`QT_QPA_PLATFORM=offscreen`): charts are rendered and checked, sprites and the call protocol are unit-tested.

Not covered by automated tests: microphone and speakers, the overlay on a real desktop (transparency, always-on-top, global keyboard capture), Spotify, e-mail, model calls.

## Conventions

- One responsibility per module; shared mutable state only in `rika.state`.
- Platform-specific code goes in `rika.compat`.
- Comments in French, identifiers in English, documentation in English.
- The version lives in `Rika.py` only; `pyproject.toml`, packaging scripts and the changelog check read it.

## Releasing

1. Bump `__version__` by one on the last component (`1.0.0` → `1.0.1`).
2. Add a `## vX.Y.Z` section to `CHANGELOG.md` (used as release notes).
3. Push the commit and the `vX.Y.Z` tag: the *Release* workflow verifies, builds and publishes.
