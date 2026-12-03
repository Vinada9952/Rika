# Configuration

`rika setup` writes `settings.json` in the data directory (owner-only permissions on POSIX). A complete example is in [`examples/settings.example.json`](../examples/settings.example.json).

## Data directory

Resolved by `rika.paths.home_dir()`: `RIKA_HOME` → current directory if it contains `settings.json` → `~/.config/rika` (Linux), `%APPDATA%\Rika` (Windows), `~/Library/Application Support/Rika` (macOS).

Paths in `settings.json` stay relative (`./cache/`, `./assets/...`). `./assets/default/...` and `./assets/gui/...` point to the resources shipped with Rika; everything else lives in the data directory.

## Main keys

| Key | Meaning |
|---|---|
| `assistant-name`, `call.names`, `call.hotkey` | name, recognised spellings, global hotkey (`ctrl+alt+r`) |
| `api.api-key`, `api.max-api-retries` | OmniRoute key and retry count |
| `audio.*` | voice, volume, time limits, confirmation sound |
| `directories.apps-path` | where installed applications are searched (defaults depend on the platform) |
| `email.*` | SMTP server, user and agent mailboxes (use app passwords) |
| `gui.color`, `gui.font`, `gui.communication-port` | overlay appearance and local port |
| `gui.autostart`, `gui.enabled` | start the GUI automatically; disable it entirely (headless) |
| `server.url`, `server.token` | optional conversation sync server and its bearer token |
| `spotify-player.*` | Spotify client id/secret, devices, volume |
| `reset-protocol-name` | protocol that clears the conversation memory |

## Custom protocols

`assets/protocols/protocols.json` lists actions the assistant can trigger by name. Arguments of `command` are separated by `|` (otherwise the command is split like a shell would). See [`examples/protocols.example.json`](../examples/protocols.example.json).

## Environment variables

| Variable | Effect |
|---|---|
| `RIKA_HOME` | data directory |
| `RIKA_ASSETS` | bundled assets directory |
| `RIKA_SERVER_HOST`, `RIKA_SERVER_PORT`, `RIKA_SERVER_TOKEN` | `rika server` (non-loopback host requires a token) |
