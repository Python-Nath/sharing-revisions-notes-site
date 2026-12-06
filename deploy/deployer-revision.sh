#!/bin/sh
# Run on the server from a trusted copy of this script.
set -eu

if [ "$#" -lt 2 ] || [ "$#" -gt 3 ] || [ "${3:---forcer}" != "--forcer" ]; then
    echo "Usage: sh deployer-revision.sh SERVER_REPOSITORY FULL_SHA [--forcer]" >&2
    exit 2
fi

repository=$1
revision=$2
force=${3:-}
case "$revision" in
    *[!0-9a-f]*|'') echo "Invalid Git SHA." >&2; exit 2 ;;
esac
[ "${#revision}" -eq 40 ] || { echo "Incomplete Git SHA." >&2; exit 2; }

project_root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
compose="$project_root/compose.yaml"
if [ "$(git -C "$repository" rev-parse --verify "$revision^{commit}")" != "$revision" ]; then
    echo "Revision not found in the server repository." >&2
    exit 2
fi

if ! git -C "$repository" merge-base --is-ancestor "$revision" refs/remotes/origin/main; then
    echo "The revision must belong to origin/main. Fetch main from GitHub first." >&2
    exit 2
fi

# The timer and GitHub Actions share the same lock.
git_dir=$(git -C "$repository" rev-parse --absolute-git-dir)
exec 9>"$git_dir/deploiement.lock"
flock 9

source_dir=$(mktemp -d)
trap 'rm -rf -- "$source_dir"' EXIT
git -C "$repository" archive --output="$source_dir/revision.tar" "$revision"
mkdir "$source_dir/code"
tar -xf "$source_dir/revision.tar" -C "$source_dir/code"
image="sharing-revisions-notes-site-local:$revision"
set --
if [ "${force:-}" = "--forcer" ]; then
    set -- --no-cache --pull
fi
docker build "$@" --label "org.opencontainers.image.revision=$revision" --tag "$image" "$source_dir/code"
docker run --rm "$image" python tests/test_flows.py

container=$(docker compose --project-directory "$project_root" -f "$compose" ps -q site)
if [ -n "$container" ]; then
    previous_image=$(docker inspect --format '{{.Image}}' "$container")
    docker tag "$previous_image" sharing-revisions-notes-site-local:precedente
fi
set --
if [ "${force:-}" = "--forcer" ]; then
    set -- --force-recreate
fi
if ! SITE_IMAGE="$image" docker compose --project-directory "$project_root" -f "$compose" up --detach --wait --pull never "$@"; then
    if [ -n "$container" ]; then
        SITE_IMAGE=sharing-revisions-notes-site-local:precedente docker compose --project-directory "$project_root" -f "$compose" up --detach --wait --pull never
    fi
    exit 1
fi
docker tag "$image" sharing-revisions-notes-site-local:initial
