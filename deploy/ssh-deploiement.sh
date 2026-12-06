#!/bin/sh
# Forced command for the GitHub Actions SSH key. It does not expose a remote shell.
set -eu

if [ "$#" -ne 1 ]; then
    echo "The server Git repository is required." >&2
    exit 2
fi
script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec sh "$script_dir/deployer-revision.sh" "$1" "${SSH_ORIGINAL_COMMAND:-}"
