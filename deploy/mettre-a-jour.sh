#!/bin/sh
# The systemd service runs this script outside the web container.
set -eu

project_root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$project_root"
container=$(docker compose ps -q site)
active_revision=
update_request=
if [ -n "$container" ]; then
    active_revision=$(docker inspect --format '{{ index .Config.Labels "org.opencontainers.image.revision" }}' "$container")
    docker compose exec -T site flask --app app verifier-stockage || echo "Storage check unavailable." >&2
    update_request=$(docker compose exec -T site flask --app app demande-mise-a-jour)

fi

GIT_TERMINAL_PROMPT=0 git fetch --no-tags origin refs/heads/main:refs/remotes/origin/main
revision=$(git rev-parse refs/remotes/origin/main)

if [ -n "$update_request" ]; then
    sh deploy/deployer-revision.sh "$project_root" "$revision" --forcer
    docker compose exec -T site flask --app app terminer-mise-a-jour "$update_request"
elif [ "$revision" != "$active_revision" ]; then
    sh deploy/deployer-revision.sh "$project_root" "$revision"
fi
