#!/usr/bin/env bash

set -e

RESET='\033[0m'
BLUE='\033[0;34m'
GREEN='\033[0;32m'
RED='\033[0;31m'

info() {
    echo -e "${BLUE}[INFO]${RESET} $1"
}

success() {
    echo -e "${GREEN}[OK]${RESET} $1"
}

error() {
    echo -e "${RED}[ERROR]${RESET} $1"
    exit 1
}

# Vérification du projet
info "Vérification du projet..."

[[ -f "requirements.txt" ]] || error "requirements.txt introuvable."
[[ -f "Rust/Cargo.toml" ]] || error "Cargo.toml introuvable."
[[ -f "Rust/pyproject.toml" ]] || error "Rust/pyproject.toml introuvable."

success "Structure du projet détectée."

# Vérification des outils
command -v uv >/dev/null 2>&1 || error "uv est introuvable."
command -v cargo >/dev/null 2>&1 || error "Cargo est introuvable."

success "Outils détectés."

# Installation de Python 3.12
info "Vérification de Python 3.12..."

uv python install 3.12

success "Python 3.12 disponible."

# Création de l'environnement virtuel
if [[ ! -f ".venv/bin/activate" ]] || \
   ! grep -q "3.12" .venv/pyvenv.cfg; then

    info "Création de l'environnement Python 3.12..."

    rm -rf .venv
    uv venv --python 3.12
fi

source .venv/bin/activate

success "Environnement Python activé."

# Installation de Maturin
info "Installation de Maturin..."

uv pip install maturin

success "Maturin installé."

# Installation des dépendances Python
info "Installation des dépendances Python..."

uv pip install -r requirements.txt

success "Dépendances Python installées."

# Compilation Rust
info "Compilation du module Rust..."

maturin develop \
    --release \
    --manifest-path Rust/Cargo.toml

success "Module Rust compilé et installé."

echo
success "Build terminé !"
