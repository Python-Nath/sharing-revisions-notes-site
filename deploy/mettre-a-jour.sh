#!/bin/sh
# Le service systemd exécute ce script hors du conteneur web.
set -eu

racine=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$racine"
GIT_TERMINAL_PROMPT=0 git fetch --no-tags origin refs/heads/main:refs/remotes/origin/main
revision=$(git rev-parse refs/remotes/origin/main)
conteneur=$(docker compose ps -q site)
revision_active=
demande=
if [ -n "$conteneur" ]; then
    revision_active=$(docker inspect --format '{{ index .Config.Labels "org.opencontainers.image.revision" }}' "$conteneur")
    demande=$(docker compose exec -T site flask --app app demande-mise-a-jour)
fi

if [ -n "$demande" ]; then
    sh deploy/deployer-revision.sh "$racine" "$revision" --forcer
    docker compose exec -T site flask --app app terminer-mise-a-jour "$demande"
elif [ "$revision" != "$revision_active" ]; then
    sh deploy/deployer-revision.sh "$racine" "$revision"
fi
