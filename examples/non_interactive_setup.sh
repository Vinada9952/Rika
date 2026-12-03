#!/usr/bin/env bash
# Initialise Rika sans questions (CI, image de conteneur, déploiement scripté).
# Les valeurs viennent de l'environnement : aucune clé n'est écrite dans ce fichier.
set -euo pipefail
: "${OMNIROUTE_API_KEY:?définissez OMNIROUTE_API_KEY}"

RIKA_HOME="${RIKA_HOME:-$HOME/.config/rika}" rika setup \
    --non-interactive --skip-tools \
    --api-key "$OMNIROUTE_API_KEY" \
    --user-name "${RIKA_USER_NAME:-User}" \
    --user-email "${RIKA_USER_EMAIL:-user@example.com}"
