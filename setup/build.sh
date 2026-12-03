#!/usr/bin/env bash
# Construit Rika en local pour Linux : compilation Nuitka puis paquets .deb et .rpm.
#
#   ./setup/build.sh                  compile puis crée le .deb et le .rpm dans dist/
#   ./setup/build.sh --only deb       un seul format (deb ou rpm)
#   ./setup/build.sh --skip-compile   réutilise build/dist déjà compilé
#   ./setup/build.sh --jobs 8         nombre de tâches de compilation (défaut : nombre de cœurs)
#
# Prérequis système : gcc, patchelf, curl ou go (pour nfpm), en-têtes PortAudio.
# uv et nfpm sont installés automatiquement s'ils manquent (build/tools pour nfpm).
set -euo pipefail
cd "$(dirname "$0")/.."   # racine du dépôt

NFPM_VERSION="2.37.1"
FORMATS="deb rpm"
SKIP_COMPILE=0
JOBS="$(nproc 2>/dev/null || echo 2)"

while [ $# -gt 0 ]; do
    case "$1" in
        --only) FORMATS="${2:?format manquant (deb ou rpm)}"; shift 2 ;;
        --skip-compile) SKIP_COMPILE=1; shift ;;
        --jobs) JOBS="${2:?nombre manquant}"; shift 2 ;;
        -h|--help) sed -n '2,10p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
        *) echo "Option inconnue : $1" >&2; exit 2 ;;
    esac
done
case "$FORMATS" in deb|rpm|"deb rpm") ;; *) echo "Format invalide : $FORMATS" >&2; exit 2 ;; esac

die() { echo "ERREUR : $*" >&2; exit 1; }

# ── architecture ────────────────────────────────────────────────────────────
case "$(uname -m)" in
    x86_64) ARCH=amd64; NFPM_ARCH=x86_64 ;;
    aarch64|arm64) ARCH=arm64; NFPM_ARCH=arm64 ;;
    *) die "architecture non gérée : $(uname -m)" ;;
esac

# ── prérequis système ───────────────────────────────────────────────────────
install_hint() {
    if command -v apt-get >/dev/null; then echo "sudo apt install $1";
    elif command -v dnf >/dev/null; then echo "sudo dnf install $2";
    else echo "installez : $1"; fi
}
missing=""
command -v gcc >/dev/null || missing="$missing gcc"
command -v patchelf >/dev/null || missing="$missing patchelf"
if [ -n "$missing" ]; then
    die "outils manquants :$missing\n  $(install_hint "build-essential patchelf" "gcc patchelf")"
fi
if ! pkg-config --exists portaudio-2.0 2>/dev/null && [ ! -f /usr/include/portaudio.h ]; then
    die "en-têtes PortAudio introuvables (nécessaires pour installer PyAudio)\n  $(install_hint "portaudio19-dev" "portaudio-devel")"
fi

# ── uv ──────────────────────────────────────────────────────────────────────
if ! command -v uv >/dev/null; then
    command -v curl >/dev/null || die "curl est requis pour installer uv"
    echo "Installation de uv..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.local/bin:$PATH"
fi

# ── nfpm ────────────────────────────────────────────────────────────────────
TOOLS="$PWD/build/tools"
mkdir -p "$TOOLS"
export PATH="$TOOLS:$PATH"
if ! command -v nfpm >/dev/null; then
    echo "Installation de nfpm $NFPM_VERSION dans build/tools..."
    if command -v go >/dev/null; then
        GOBIN="$TOOLS" go install "github.com/goreleaser/nfpm/v2/cmd/nfpm@v$NFPM_VERSION"
    elif command -v curl >/dev/null; then
        curl -fsSL "https://github.com/goreleaser/nfpm/releases/download/v$NFPM_VERSION/nfpm_${NFPM_VERSION}_Linux_${NFPM_ARCH}.tar.gz" \
            | tar -xz -C "$TOOLS" nfpm
    else
        die "impossible d'installer nfpm : ni go ni curl (voir https://nfpm.goreleaser.com/install/)"
    fi
fi
command -v nfpm >/dev/null || die "nfpm introuvable après installation"

# ── environnement Python et compilation ─────────────────────────────────────
VERSION="$(python3 setup/scripts/get_version.py)"
echo "== Rika $VERSION ($ARCH) =="
uv sync --group dev

if [ "$SKIP_COMPILE" = 1 ]; then
    [ -x build/dist/rika ] || die "--skip-compile : build/dist/rika n'existe pas encore"
    echo "Compilation ignorée (build/dist réutilisé)."
else
    uv run python setup/scripts/build_nuitka.py --jobs "$JOBS"
fi

# ── paquets ─────────────────────────────────────────────────────────────────
export VERSION ARCH
mkdir -p dist
for packager in $FORMATS; do
    nfpm package --config setup/packaging/linux/nfpm.yaml --packager "$packager" --target dist/
done
echo
echo "Paquets générés :"
ls -1 dist/ | grep -E "\.(deb|rpm)$" | sed 's/^/  dist\//'
