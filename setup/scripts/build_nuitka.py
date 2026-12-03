"""Compile Rika avec Nuitka (mode standalone) vers build/dist/.

Usage : uv run python setup/scripts/build_nuitka.py [--jobs N] [--output-dir build]

Le dossier produit (build/dist) contient l'exécutable `rika` (`rika.exe` sous Windows),
les bibliothèques et le dossier assets/ ; il sert ensuite de contenu aux paquets
.deb / .rpm (nfpm) et .msi (WiX).
"""
import argparse
import contextlib
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from get_version import read_version  # noqa: E402

# paquets chargés dynamiquement (plugins, backends) que Nuitka ne détecte pas seul
INCLUDE_PACKAGES = ["rika", "pynput", "plyer", "ddgs"]
# paquets dont les fichiers de données doivent être embarqués
INCLUDE_PACKAGE_DATA = ["edge_tts"]  # certifi est déjà géré par Nuitka


@contextlib.contextmanager
def hidden_flac_files():
    """Déplace temporairement les encodeurs FLAC de SpeechRecognition hors du paquet.

    Le plugin `dll-files` de Nuitka les prend pour des bibliothèques partagées et la
    compilation s'arrête sur `ldd` (« not a dynamic executable »), même avec
    --noinclude-dlls. On les embarque donc comme simples données depuis un dossier
    temporaire, puis on les remet en place (recognize_google en a besoin).
    """
    import importlib.util
    spec = importlib.util.find_spec("speech_recognition")
    package_dir = pathlib.Path(next(iter(spec.submodule_search_locations))) if spec and spec.submodule_search_locations else None
    flacs = sorted(package_dir.glob("flac-*")) if package_dir else []
    if not flacs:
        yield None
        return
    temp = pathlib.Path(tempfile.mkdtemp(prefix="rika-flac-"))
    moved = []
    try:
        for source in flacs:
            shutil.move(str(source), temp / source.name)
            moved.append(source)
        yield str(temp / "flac-*")
    finally:
        for source in moved:
            shutil.move(str(temp / source.name), source)
        shutil.rmtree(temp, ignore_errors=True)


def build_command(output_dir: pathlib.Path, jobs: int, flac_pattern: "str | None" = None) -> list:
    version = read_version()
    command = [
        sys.executable, "-m", "nuitka",
        "--mode=standalone",
        f"--output-dir={output_dir}",
        "--output-filename=rika",
        "--assume-yes-for-downloads",
        "--enable-plugin=pyside6",
        "--include-qt-plugins=multimedia",  # backend ffmpeg de Qt Multimedia (lecture audio)
        f"--include-data-dir={ROOT / 'assets'}=assets",
        "--product-name=Rika",
        f"--product-version={version}",
        f"--file-version={version}.0",
        "--company-name=yolezz",
        "--file-description=Rika - assistant vocal",
        f"--jobs={jobs}",
    ]
    command += [f"--include-package={name}" for name in INCLUDE_PACKAGES]
    command += [f"--include-package-data={name}" for name in INCLUDE_PACKAGE_DATA]
    # encodeur FLAC fourni avec SpeechRecognition : copié comme simple donnée (avec
    # --include-package-data, Nuitka l'analyserait comme une bibliothèque et échouerait)
    if flac_pattern:
        command.append(f"--include-data-files={flac_pattern}=speech_recognition/")
    if sys.platform.startswith("win"):
        # garde une console quand Rika est lancé depuis un terminal
        command.append("--windows-console-mode=attach")
    command.append(str(ROOT / "Rika.py"))
    return command


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", default="build", help="dossier de travail Nuitka (défaut : build)")
    parser.add_argument("--jobs", type=int, default=os.cpu_count() or 2)
    args = parser.parse_args()

    output_dir = (ROOT / args.output_dir).resolve()
    with hidden_flac_files() as flac_pattern:
        command = build_command(output_dir, args.jobs, flac_pattern)
        print("+", " ".join(command), flush=True)
        subprocess.run(command, check=True, cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT / "src")})

    produced = output_dir / "Rika.dist"
    final = output_dir / "dist"
    if not produced.is_dir():
        sys.exit(f"dossier Nuitka introuvable : {produced}")
    if final.exists():
        shutil.rmtree(final)
    shutil.copytree(produced, final, symlinks=True)
    executable = final / ("rika.exe" if sys.platform.startswith("win") else "rika")
    if not executable.is_file():
        sys.exit(f"exécutable manquant après la compilation : {executable}")
    print(f"OK : {executable}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
