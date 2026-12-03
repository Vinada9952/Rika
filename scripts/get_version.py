"""Affiche la version de Rika (source unique : src/rika/__init__.py), sans importer le paquet."""
import pathlib
import re
import sys

INIT = pathlib.Path(__file__).resolve().parent.parent / "src" / "rika" / "__init__.py"


def read_version() -> str:
    match = re.search(r'^__version__\s*=\s*"(\d+\.\d+\.\d+)"', INIT.read_text(encoding="utf-8"), re.M)
    if not match:
        sys.exit(f"version introuvable dans {INIT}")
    return match.group(1)


if __name__ == "__main__":
    print(read_version())
