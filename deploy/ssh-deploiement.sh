#!/bin/sh
# Commande forcée de la clé SSH GitHub Actions. Aucun shell distant n'est exposé.
set -eu

if [ "$#" -ne 1 ]; then
    echo "Dépôt Git du serveur requis." >&2
    exit 2
fi
racine=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec sh "$racine/deployer-revision.sh" "$1" "${SSH_ORIGINAL_COMMAND:-}"
