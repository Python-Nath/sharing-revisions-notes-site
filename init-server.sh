#!/bin/sh
# Installation Docker sur un serveur Linux avec systemd.
set -eu

racine=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cd "$racine"
utilisateur=$(id -un)
docker compose version
docker info --format '{{.ServerVersion}}' >/dev/null
command -v flock >/dev/null
GIT_TERMINAL_PROMPT=0 git fetch --no-tags origin refs/heads/main:refs/remotes/origin/main
revision=$(git rev-parse refs/remotes/origin/main)
sh deploy/deployer-revision.sh "$racine" "$revision"

# systemd utilise % pour des substitutions, même dans une chaîne entre guillemets.
chemin_unite=$(printf '%s' "$racine" | sed 's/\\/\\\\/g; s/"/\\"/g; s/%/%%/g')
sudo tee /etc/systemd/system/fiches-revisions-update.service >/dev/null <<EOF
[Unit]
Description=Mise à jour du site Fiches de révision
After=docker.service network-online.target
Wants=network-online.target
Requires=docker.service

[Service]
Type=oneshot
User=$utilisateur
WorkingDirectory="$chemin_unite"
ExecStart=/bin/sh deploy/mettre-a-jour.sh
EOF

sudo tee /etc/systemd/system/fiches-revisions-update.timer >/dev/null <<'EOF'
[Unit]
Description=Vérification périodique des mises à jour de Fiches de révision

[Timer]
OnBootSec=1min
OnUnitInactiveSec=1min
AccuracySec=5s

[Install]
WantedBy=timers.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable --now fiches-revisions-update.timer
printf '%s\n' 'Site démarré. Pour une base neuve : docker compose exec site flask --app app creer-proprietaire'
