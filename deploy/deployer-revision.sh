#!/bin/sh
# À exécuter sur le serveur, depuis une copie de confiance de ce script.
set -eu

if [ "$#" -ne 2 ]; then
    echo "Usage : sh deployer-revision.sh DEPOT_GIT_DU_SERVEUR SHA_COMPLET" >&2
    exit 2
fi

depot=$1
revision=$2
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

docker compose --project-directory "$racine" -f "$compose" exec -T site flask --app app verifier-revision "$revision"
source_dir=$(mktemp -d)
trap 'rm -rf -- "$source_dir"' EXIT
git -C "$depot" archive --output="$source_dir/revision.tar" "$revision"
mkdir "$source_dir/code"
tar -xf "$source_dir/revision.tar" -C "$source_dir/code"
image="sharing-revisions-notes-site-local:$revision"
docker build --tag "$image" "$source_dir/code"
docker run --rm "$image" python tests/test_flows.py
docker compose --project-directory "$racine" -f "$compose" exec -T site flask --app app verifier-revision "$revision"
SITE_IMAGE="$image" docker compose --project-directory "$racine" -f "$compose" up --detach --wait --pull never
