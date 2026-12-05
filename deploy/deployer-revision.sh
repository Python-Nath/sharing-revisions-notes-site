#!/bin/sh
# À exécuter sur le serveur, depuis une copie de confiance de ce script.
set -eu

if [ "$#" -lt 2 ] || [ "$#" -gt 3 ] || [ "${3:---forcer}" != "--forcer" ]; then
    echo "Usage : sh deployer-revision.sh DEPOT_GIT_DU_SERVEUR SHA_COMPLET [--forcer]" >&2
    exit 2
fi

depot=$1
revision=$2
force=${3:-}
case "$revision" in
    *[!0-9a-f]*|'') echo "SHA Git invalide." >&2; exit 2 ;;
esac
[ "${#revision}" -eq 40 ] || { echo "SHA Git incomplet." >&2; exit 2; }

racine=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
compose="$racine/compose.yaml"
if [ "$(git -C "$depot" rev-parse --verify "$revision^{commit}")" != "$revision" ]; then
    echo "Révision absente du dépôt du serveur." >&2
    exit 2
fi

if ! git -C "$depot" merge-base --is-ancestor "$revision" refs/remotes/origin/main; then
    echo "La révision doit appartenir à origin/main. Récupère d’abord la branche main depuis GitHub." >&2
    exit 2
fi

# Le minuteur et GitHub Actions partagent le même verrou.
git_dir=$(git -C "$depot" rev-parse --absolute-git-dir)
exec 9>"$git_dir/deploiement.lock"
flock 9

source_dir=$(mktemp -d)
trap 'rm -rf -- "$source_dir"' EXIT
git -C "$depot" archive --output="$source_dir/revision.tar" "$revision"
mkdir "$source_dir/code"
tar -xf "$source_dir/revision.tar" -C "$source_dir/code"
image="sharing-revisions-notes-site-local:$revision"
set --
if [ "${force:-}" = "--forcer" ]; then
    set -- --no-cache --pull
fi
docker build "$@" --label "org.opencontainers.image.revision=$revision" --tag "$image" "$source_dir/code"
docker run --rm "$image" python tests/test_flows.py

conteneur=$(docker compose --project-directory "$racine" -f "$compose" ps -q site)
if [ -n "$conteneur" ]; then
    ancienne=$(docker inspect --format '{{.Image}}' "$conteneur")
    docker tag "$ancienne" sharing-revisions-notes-site-local:precedente
fi
set --
if [ "${force:-}" = "--forcer" ]; then
    set -- --force-recreate
fi
if ! SITE_IMAGE="$image" docker compose --project-directory "$racine" -f "$compose" up --detach --wait --pull never "$@"; then
    if [ -n "$conteneur" ]; then
        SITE_IMAGE=sharing-revisions-notes-site-local:precedente docker compose --project-directory "$racine" -f "$compose" up --detach --wait --pull never
    fi
    exit 1
fi
docker tag "$image" sharing-revisions-notes-site-local:initial
