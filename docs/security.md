# Security report

Scope: desktop application with a local GUI socket, language-model driven tools, optional sync server. Two audit passes were made on the refactored code.

## Fixed

### HIGH – GUI socket exposed on all interfaces without authentication
`0.0.0.0` bind, no authentication: any host on the network could connect, receive what Rika displays and inject text as the user.
**Fix:** bind `127.0.0.1`, per-session token in an owner-only file, strict message validation (type whitelist, size caps, line framing). **Status:** fixed.

### HIGH – Command injection through widget dependencies
`os.system(f"pip3 install {dependency}")` with a string produced by the language model.
**Fix:** package names validated by regex, at most 10, installed with `subprocess.run([...])` without a shell. **Status:** fixed (see accepted risks).

### HIGH – Path traversal in file tools
File names from the model were concatenated to `~/Downloads/` (`../` could read/overwrite any file the user can write, extension filter only on the suffix).
**Fix:** `safe_download_path` refuses separators, `..`, null bytes and symlinks leaving the folder; size limits; exclusive creation for new files. **Status:** fixed.

### MEDIUM – Synchronisation server open on the network
Flask on `0.0.0.0`, no authentication, unbounded body: anyone could read or replace the conversation (and thus inject instructions to the assistant).
**Fix:** loopback by default, bearer token, request size and shape limits, refusal to start on a public interface without a token. **Status:** fixed.

### MEDIUM – Shell usage for protocols, editor and application launch
`shell=True` with lists, Windows-only flags. **Fix:** direct process APIs; protocols run through `cmd /c` on Windows only (documented user-authored file). **Status:** fixed.

### MEDIUM – Unbounded waits and growth
No timeout on router and sync requests, unbounded log list rewritten at every call, unbounded socket buffers. **Fix:** timeouts, bounded log, bounded buffers. **Status:** fixed.

### LOW – Chart data
Chart data comes from the model; it is validated (types, finite numbers, size limits) before being sent as JSON on the standard input of a `rika chart` process (no shell, no command line argument).

### LOW – Secrets file permissions, partial writes
`settings.json` created with `0600` on POSIX; all JSON files written atomically. **Status:** fixed. On Windows the file inherits the permissions of the user profile.

## Accepted risks / need a decision

### HIGH – Generated widgets execute arbitrary Python
The widget tool asks the model for a script and runs it with the user's privileges, after installing the packages it requests. A prompt injection (web page, e-mail read by the assistant) could lead to code execution. Mitigated only by dependency validation.
**Proposal (architectural, not applied):** a `widgets.enabled` setting off by default, or execution in a sandbox / with explicit user confirmation. Tell me which behaviour you want.

### MEDIUM – Secrets in clear text
API key and mail passwords are stored in `settings.json` (owner-only on POSIX). Encryption (OS keyring) would change the setup flow and is listed in `docs/TODO.md`.

### LOW – Model router on plain HTTP
`http://localhost:20128` carries the API key on loopback only.

## Second pass
After the fixes: no new `shell=True` or `os.system` use (`grep` in CI is not enforced); tests cover each fix (`tests/test_files.py`, `test_gui_protocol.py` and `test_gui_bridge.py` (now covering `ui/protocol.py` and `ui/bridge.py`), `test_server.py`, `test_widget_and_logs.py`). Not audited: third-party dependencies for CVEs (run `uv pip audit` or Dependabot), the generated widget code itself.
