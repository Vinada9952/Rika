# Packaging and releases

| Output | Tool | Script |
|---|---|---|
| standalone build `build/dist/` | [Nuitka](https://nuitka.net) `--mode=standalone` | `setup/scripts/build_nuitka.py` |
| `.deb`, `.rpm` (amd64, arm64) | [nfpm](https://nfpm.goreleaser.com) | `setup/build.sh`, `setup/packaging/linux/nfpm.yaml` |
| `.msi` (x64) | WiX Toolset 5.0.2 (`wix build`) | `setup/build.bat`, `setup/packaging/windows/rika.wxs` |

The package installs the build in `/opt/rika` (Linux) or `Program Files\Rika` (Windows) and links `/usr/bin/rika`. User data stays in the per-user data directory, so the installation directory is read-only.

## Locally

Linux (needs `gcc`, `patchelf` and the PortAudio headers; `uv` and `nfpm` are installed automatically when missing):

```bash
./setup/build.sh              # → dist/rika_<version>_<arch>.deb and dist/rika-<version>-1.<arch>.rpm
./setup/build.sh --only deb   # one format
./setup/build.sh --skip-compile # reuse build/dist
```

Windows (needs a C compiler, Visual Studio Build Tools or the MinGW that Nuitka downloads, and the .NET SDK; `uv` and WiX 5.0.2 are installed automatically when missing):

```bat
setup\build.bat                :: → dist\Rika-<version>-x64.msi
setup\build.bat --skip-compile :: reuse build\dist
```

Each script builds the formats of its own system: `.deb`/`.rpm` need the Linux build, `.msi` the Windows build (the packages embed a compiled, platform-specific application).

```text
```

## GitHub Actions

- `ci.yml`: lint and tests on Ubuntu and Windows for each push and pull request.
- `release.yml`: on a `vX.Y.Z` tag (or manually) verifies the tag against the code version, runs lint and tests, builds Linux amd64 + arm64 and Windows x64 in parallel, uploads them as workflow artifacts and, for tags, creates the GitHub release with notes taken from `CHANGELOG.md` and the `.deb`/`.rpm`/`.msi` attached.

`setup/scripts/build_nuitka.py` temporarily moves the FLAC encoders of SpeechRecognition out of the package while Nuitka runs (its `dll-files` plugin otherwise aborts with an `ldd` error) and ships them as plain data; they are restored afterwards.

WiX 6 and later require an Open Source Maintenance Fee, hence WiX is pinned to 5.0.2.

## Known points to check on first release

Nuitka cannot see packages loaded dynamically at run time; `setup/scripts/build_nuitka.py` lists the ones known (`pynput`, `plyer`, `ddgs`) and data packages (`edge_tts`, plus the FLAC encoders of `speech_recognition`). If a feature is missing in a compiled build, run `build/dist/rika` from a terminal, read the import error and add the package to those lists. Test the produced packages on a clean machine before publishing widely.
