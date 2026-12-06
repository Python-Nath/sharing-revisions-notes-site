#!/bin/sh
# Install Docker deployment on a Linux server with systemd.
set -eu

project_root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cd "$project_root"
service_user=$(id -un)
docker compose version
docker info --format '{{.ServerVersion}}' >/dev/null
command -v flock >/dev/null
GIT_TERMINAL_PROMPT=0 git fetch --no-tags origin refs/heads/main:refs/remotes/origin/main
revision=$(git rev-parse refs/remotes/origin/main)
sh deploy/deployer-revision.sh "$project_root" "$revision"

# systemd expands percent specifiers even in quoted strings.
unit_path=$(printf '%s' "$project_root" | sed 's/\\/\\\\/g; s/"/\\"/g; s/%/%%/g')
sudo tee /etc/systemd/system/fiches-revisions-update.service >/dev/null <<EOF
[Unit]
Description=Revision notes site update
After=docker.service network-online.target
Wants=network-online.target
Requires=docker.service

[Service]
Type=oneshot
User=$service_user
WorkingDirectory="$unit_path"
ExecStart=/bin/sh deploy/mettre-a-jour.sh
EOF

sudo tee /etc/systemd/system/fiches-revisions-update.timer >/dev/null <<'EOF'
[Unit]
Description=Periodically check for revision notes site updates

[Timer]
OnBootSec=1min
OnUnitInactiveSec=1min
AccuracySec=5s

[Install]
WantedBy=timers.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable --now fiches-revisions-update.timer
printf '%s\n' 'Site started. To initialize a new database: docker compose exec site flask --app app creer-proprietaire'
