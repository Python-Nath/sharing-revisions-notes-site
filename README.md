# Sharing Revisions Notes Site

[![Docker tests](https://github.com/Python-Nath/sharing-revisions-notes-site/actions/workflows/test-docker.yml/badge.svg)](https://github.com/Python-Nath/sharing-revisions-notes-site/actions/workflows/test-docker.yml)
[![GitHub stars](https://img.shields.io/github/stars/Python-Nath/sharing-revisions-notes-site)](https://github.com/Python-Nath/sharing-revisions-notes-site/stargazers)
[![Latest release](https://img.shields.io/github/v/release/Python-Nath/sharing-revisions-notes-site)](https://github.com/Python-Nath/sharing-revisions-notes-site/releases)
[![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)](#development)

**A self-hosted site for publishing, finding and sharing revision notes.**

[Install with Docker](#install-docker-on-the-server) · [Screenshots](docs/apercu.md) · [Technical reference](documentation/reference/README.md) · [Linux executables](#linux-executables)

![The revision catalog in the Azur theme](docs/apercu/theme-azur.jpg)

## Features

- Browse courses by subject, grade and specialization, or search by title, description, author and minimum stars.
- On the home page, the first twelve notes are ranked by stars until a course or search is selected. Ties are sorted by title and ID. Notes appear one per row with the course, author, file, stars and direct actions visible.
- Publish a file with a title and description. The signed-in account is recorded as its author. Public downloads use a sanitized filename.
- Student, moderator and administrator accounts with a single site owner. First login requires changing the temporary password.
- One star per account and sheet. Comments can reach students, staff or both. One handler can follow the comment and remove it after correcting the sheet.
- Global audit for the owner and a personal audit for each account. The owner can pause the service and retain access.
- Paper, Azur and Night themes. Choose a theme at first login or under Settings. Preferences follow the account.
- The interface is available in French, English, Spanish, German and Italian. Menu labels, form help, errors, audits and course names are localized. Published notes, comments and reports retain their original text.

## Moderation and storage

Members can report a note or an account. Authorized staff can warn users, resolve reports, suspend accounts and send private messages. Members read those messages under **Messages**.

The storage check sends one cleanup message per publishing account when disk usage reaches **70%**. At **90%**, the owner can review the least-starred and least-downloaded files under **Audit → Storage**. These thresholds can be configured. Deleting a document frees space inside SQLite. Reducing the database file on disk may require separate maintenance.

## Architecture

Flask provides HTML views and JSON routes. A single SQLite database stores accounts, sessions, courses, notes and their files, stars, comments, reports and settings. The instance directory also stores the local JWT key unless it is provided through the environment.

- [app.py](app.py) configures Flask, SQLite and session defenses.
- [internal/](internal/README.md) contains routes, models, the starter course catalog and reusable services.
- [templates/](templates/README.md) and [static/](static/README.md) contain views and browser assets.
- [Technical reference](documentation/reference/README.md) covers Python definitions, HTML/Jinja, CSS, JavaScript and deployment scripts. The [source inventory](documentation/reference/inventaire.md) is generated from the current source tree.

## Development

```sh
python3 -m venv venv
venv/bin/python -m pip install -r requirements.txt
venv/bin/python -m flask --app app creer-proprietaire
venv/bin/python -m flask --app app run --port 8000
```

The first startup creates the course catalog. Run the end-to-end flows and check the technical inventory.

```sh
venv/bin/python tests/test_flows.py
```

```sh
python3 documentation/generer_reference.py --check
```

## Manage accounts and reports

Open **Administration → Accounts → Create account** to enter a name, username and temporary password. Use **Change role** in the account table, choose the new role and save. Use **Edit account** to correct identity details or reset a password. A reset revokes tracked sessions and requires a new password at the next login. Administrators manage students and moderators. The owner can also manage administrators.

**Report an issue** accepts a title, message, priority from 1 to 5 and an optional PNG, JPEG or WebP screenshot up to 5 MB. SQLite stores reports and attachments. Only the owner can open the private technical reports and screenshots.

## Install Docker on the server

On Debian or Ubuntu, use the official Docker APT repository. Review the instructions for your distribution if the server already has Docker packages installed. [Debian guide](https://docs.docker.com/engine/install/debian/) · [Ubuntu guide](https://docs.docker.com/engine/install/ubuntu/)

Add the official repository. The command block stops on distributions other than Debian and Ubuntu.

```sh
(
  set -eu
  . /etc/os-release
  case "$ID" in
    debian) distribution=debian; version=${VERSION_CODENAME:?} ;;
    ubuntu) distribution=ubuntu; version=${UBUNTU_CODENAME:-${VERSION_CODENAME:?}} ;;
    *) echo "Use the Docker installation guide for your distribution." >&2; exit 1 ;;
  esac

  sudo apt update
  sudo apt install ca-certificates curl
  sudo install -m 0755 -d /etc/apt/keyrings
  sudo curl -fsSL "https://download.docker.com/linux/$distribution/gpg" \
    -o /etc/apt/keyrings/docker.asc
  sudo chmod a+r /etc/apt/keyrings/docker.asc

  architecture=$(dpkg --print-architecture)
  printf 'Types: deb\nURIs: https://download.docker.com/linux/%s\nSuites: %s\nComponents: stable\nArchitectures: %s\nSigned-By: /etc/apt/keyrings/docker.asc\n' \
    "$distribution" "$version" "$architecture" |
    sudo tee /etc/apt/sources.list.d/docker.sources > /dev/null
)
```

Install Docker Engine and its Compose plugin, start the service and verify the installation.

```sh
sudo apt update
sudo apt install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo systemctl enable --now docker
sudo docker run --rm hello-world
sudo docker compose version
```

Run the following commands as a server account with access to Docker and the GitHub repository. For an existing installation, start with [Migrating an older site](#migrating-an-older-site).

```sh
git clone git@github.com:Python-Nath/sharing-revisions-notes-site.git
cd sharing-revisions-notes-site
sh init-server.sh
docker compose exec site flask --app app creer-proprietaire
curl -fsS -o /dev/null http://127.0.0.1:8000/accueil
```

The owner setup command prompts for a temporary password with hidden input. At first login, the owner sets a permanent password, chooses the default theme and language, configures disk thresholds and can create up to twenty initial accounts. Additional accounts can be created from Administration.

Installation builds and tests the image, starts the service and installs a systemd timer. The timer checks for new commits every minute. The service account needs non-interactive Git access. The Compose volume named `instance` keeps the database and local JWT key when the container is replaced.

### Updates

The timer builds and tests new commits on `main` before replacing the container. If startup fails, it attempts to restore the previous image. The owner can request a rebuild without the build cache from **Site audit → Controls → Force update**, even when the revision is unchanged. The request remains pending if deployment fails.

```sh
systemctl status fiches-revisions-update.timer
journalctl -u fiches-revisions-update.service -n 50
```

The timer updates the image. Host scripts and configuration remain in the operator’s checkout. To update those files, obtain the trusted revision and run `sh init-server.sh` again.

### Optional deployment from GitHub Actions

The [Docker deployment workflow](.github/workflows/docker.yml) takes a full commit SHA. It connects over SSH, and the server verifies that the commit belongs to its fetched `origin/main` before it builds and tests an image. Install a dedicated deploy key with an SSH forced command such as the following. Substitute the host checkout paths and public key.

```text
restrict,command="sh /chemin/de/confiance/deploy/ssh-deploiement.sh /chemin/du/depot-git-serveur" ssh-ed25519 CLE_PUBLIQUE
```

Set `DEPLOY_HOST`, `DEPLOY_USER`, `DEPLOY_SSH_KEY` and `DEPLOY_KNOWN_HOSTS` in the GitHub Actions `production` environment. Obtain the host fingerprint from a trusted source. Fetch main in the server checkout, then dispatch the workflow on `main`. On the server, the same deployment can be invoked with `sh deploy/deployer-revision.sh /path/to/checkout FULL_SHA`.

Compose mounts `instance` at `/app/instance` and exposes the website at `127.0.0.1:8000`. Use a reverse proxy for HTTPS and set `JWT_COOKIE_SECURE=1` behind it. If port 8000 is occupied, set another `SITE_PORT` while preparing the cutover. Use [deploy/nginx.conf](deploy/nginx.conf) as a local proxy example. Successfully validated images carry the full SHA, and the default image tag points to the latest successful deployment.

### Migrating an older site

1. Stop writes on the old site. Prepare a consistent backup containing `instance/users.db`, `matiere/`, `uploads/`, and, if present, `instance/site_status.json` and `contact_message/`. If you use a custom database name, save its copy as `instance/users.db`. The container user, UID 10001, needs read access to the backup.
2. Clone the repository into a new directory. Run the commands below with a fresh Docker volume and the service stopped. Set `legacy_backup` to the absolute path of the backup.

```sh
legacy_backup=/absolute/path/to/backup
docker build --tag sharing-revisions-notes-site-local:initial .
docker compose run --rm --no-deps -v "$legacy_backup:/ancien:ro" site \
  python -m internal.database.restore_legacy /ancien/instance/users.db /app/instance/users.db
docker compose run --rm --no-deps -v "$legacy_backup:/ancien:ro" site \
  flask --app app importer-ancien-site /ancien
docker compose up -d --wait --pull never
docker compose ps
```

3. Sign in with an existing user and test an older note, its attachment, comments and audit. A new JWT key can require users to sign in again. If both services need to run during the switch, set `SITE_PORT=8001` in the new service’s `.env` and update the proxy after verifying the migration. Enable updates with `sh init-server.sh`.

Database restoration refuses to overwrite an existing database. If the import reports an invalid document or metadata, fix a copy of the backup and rerun the import. The importer leaves the source files untouched and skips sheets it has already imported.

### Backup and rollback

Back up the instance data while the service is stopped, or use the SQLite backup API. Keep the deployed image and proxy configuration. To roll back a migration, restore the proxy target and restart the earlier service with its saved data. Preserve any writes that happened after the cutover separately.

## Security

Account changes are protected by role checks and CSRF. Password changes revoke other tracked sessions, and a suspended account must sign in again after reactivation. Failed login attempts are counted in SQLite across server workers for ten minutes. Report security issues privately to the maintainer.

## Linux executables

[GitHub releases](https://github.com/Python-Nath/sharing-revisions-notes-site/releases) can include standalone Linux x86-64 builds from PyInstaller and Nuitka. Extract the chosen archive and run the executable.

```sh
./fiches-pyinstaller-linux-x86_64 --data-dir ./instance creer-proprietaire
./fiches-pyinstaller-linux-x86_64 --data-dir ./instance --port 8000
```

The owner’s temporary password is requested in the terminal. Complete setup after signing in. Outside Docker, schedule the executable’s `verifier-stockage` command to check disk usage. [Build and verification details](documentation/reference/scripts.md).
