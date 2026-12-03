#!/usr/bin/env bash
# Installation de Rika depuis les sources (Linux / macOS) : dépendances système, dépôt, environnement, initialisation.
#
#   ./install.sh                 installe dans ~/.local/share/rika-src (ou utilise le dépôt courant)
#   ./install.sh --system-deps   installe aussi ffmpeg, portaudio... via apt/dnf (demande sudo)
set -euo pipefail

REPO_URL="https://github.com/Vinada9952/Rika.git"
TARGET="${RIKA_SRC:-$HOME/.local/share/rika-src}"
SYSTEM_DEPS=0
[ "${1:-}" = "--system-deps" ] && SYSTEM_DEPS=1

if [ "$SYSTEM_DEPS" = 1 ]; then
    if command -v apt-get >/dev/null; then
        sudo apt-get update
        sudo apt-get install -y git ffmpeg portaudio19-dev libportaudio2 python3-tk curl
    elif command -v dnf >/dev/null; then
        sudo dnf install -y git portaudio-devel python3-tkinter curl
        echo "ffmpeg n'est pas dans les dépôts Fedora de base : activez RPM Fusion puis 'sudo dnf install ffmpeg'."
    else
        echo "Gestionnaire de paquets non reconnu : installez git, ffmpeg et portaudio manuellement." >&2
    fi
fi

command -v git >/dev/null || { echo "git est requis." >&2; exit 1; }
if ! command -v uv >/dev/null; then
    echo "Installation de uv..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.local/bin:$PATH"
fi

# déjà dans une copie du dépôt ? sinon clone / mise à jour
if [ -f "pyproject.toml" ] && grep -q '^name = "rika"' pyproject.toml; then
    TARGET="$(pwd)"
elif [ -d "$TARGET/.git" ]; then
    git -C "$TARGET" pull --ff-only
else
    git clone "$REPO_URL" "$TARGET"
fi

cd "$TARGET"
uv sync
uv run rika setup
echo
echo "Installation terminée. Lancez Rika avec :  cd '$TARGET' && uv run rika"
