#!/bin/sh
set -eu
binary=$1
data=$(mktemp -d)
pid=
cleanup() {
    if [ -n "$pid" ]; then kill "$pid" 2>/dev/null || true; wait "$pid" 2>/dev/null || true; fi
    rm -rf -- "$data"
}
trap cleanup EXIT
"$binary" --data-dir "$data" creer-proprietaire --identifiant fumee --mot-de-passe 'Mot-Fumee-2026'
"$binary" --data-dir "$data" --port 8051 >"$data/server.log" 2>&1 &
pid=$!
for i in $(seq 1 40); do
    if curl -fsS http://127.0.0.1:8051/accueil -o "$data/index"; then break; fi
    sleep 1
done
if ! grep -q 'Fiches de révision' "$data/index"; then cat "$data/server.log"; exit 1; fi
curl -fsS http://127.0.0.1:8051/auth/login-page | grep -q 'Connexion'
curl -fsS http://127.0.0.1:8051/internal-inexistant -o /dev/null && exit 1
curl -fsS http://127.0.0.1:8051/auth/static/login.js | grep -q 'form-login'
test -s "$data/users.db"
