# Sharing Revisions Notes Site

Site de fiches de révision entre élèves. On choisit une matière, une classe et une spécialité, on lit les fiches, on les télécharge, et un compte permet d'en publier.

[Documentation](https://python-nath.github.io/sharing-revisions-notes-site/#guide-0)

## Fonctions

- Cours rangés en `matiere / classe / spécialité`.
- Publication avec titre, description et fichier. L'auteur enregistré est le compte connecté.
- Téléchargement ouvert sans compte. Le nom envoyé au navigateur est nettoyé.
- Comptes : élève, modérateur, administrateur, et un seul propriétaire.
- Étoiles, une par compte et par fiche. Le classement est sur l'audit du propriétaire.
- Commentaires sur n'importe quelle fiche. Visibilité : tous les élèves, seulement l'équipe, ou les deux. Une seule personne suit un commentaire. Elle peut le retirer après avoir modifié la fiche.
- Recherche de fiches (texte, auteur, étoiles minimum). Recherche de comptes pour le modérateur, l'admin et le propriétaire.
- Audit du site pour le propriétaire, audit personnel limité aux fiches du compte.
- Mot de passe à choisir à la première connexion, et modifiable ensuite depuis le menu.
- Le propriétaire peut suspendre le site. Lui seul continue de passer.

## Technique

- Python, Flask, cookies JWT, CSRF.
- SQLite pour les comptes, les sessions, les étoiles et les commentaires.
- Fichiers : JSON dans `matiere/`, document dans `uploads/`.
- Pages HTML, CSS et JavaScript. Le script construit les cartes sans injecter de HTML.

## Installation

Python 3 et Git.

```bash
cd /opt
git clone https://github.com/Python-Nath/sharing-revisions-notes-site.git
cd sharing-revisions-notes-site

sudo apt install python3-venv
python3 -m venv ./venv
source ./venv/bin/activate
pip install -r requirements.txt

python make_structure.py
python init_users.py
sh init-server.sh
```

`make_structure.py` crée les dossiers de cours. `init_users.py` crée les comptes de démonstration. Leur mot de passe devra être changé à la première connexion. `init-server.sh` propose le service systemd et Nginx, ou le lancement local. Sur le choix 1, il écrit les variables d'environnement commentées dans `/etc/sharing-revisions-notes-site.env`.

Le choix 2 utilise `./venv/bin/python` s'il existe. La commande `python` seule n'est pas fournie par toutes les machines.

## Développement

```bash
source ./venv/bin/activate
python app.py
```

L'application écoute le port 8000. Le débogueur Flask reste éteint.

```bash
./venv/bin/python tests/test_flows.py
sh clean.sh
```

`clean.sh` vide `matiere/` et `uploads/` en dehors des `.gitkeep`.

## Documentation

Le dossier `documentation/` se lit dans le navigateur, sans lancer le site et sans l'appeler.

Ouvrir `documentation/index.html`. Le menu sépare la présentation, Python, JavaScript, HTML et CSS. Chaque fiche liste les variables et les actions dans l'ordre. La recherche parcourt ces textes.

## Structure

- `app.py` : application, cookies, en-têtes, envoi et téléchargement.
- `auth/` : connexion, déconnexion, mot de passe.
- `users/` : espace élève et audit de ses fiches.
- `moderator/`, `admin/`, `owner/` : modération, comptes, audit du site.
- `fiches/` : étoiles et commentaires.
- `info/` : matières, classes, spécialités, liste et recherche.
- `database/model.py` : comptes, sessions, étoiles, commentaires.
- `utils/` : chemins, fichiers, droits, recherche, audits.
- `templates/`, `static/` : pages, style, scripts.
- `matiere/`, `uploads/` : fiches.
- `init_users.py`, `make_structure.py`, `init-server.sh`, `clean.sh`.

## Gestion des comptes

Ouvre **Administration → Comptes → Créer un compte** pour saisir le nom, le prénom, l’identifiant et un mot de passe provisoire. Dans le tableau, **Modifier le compte** permet de corriger l’identité et de réinitialiser le mot de passe. La réinitialisation ferme les sessions suivies et impose un changement de mot de passe à la connexion suivante.

Les administrateurs gèrent les élèves et les modérateurs. Le propriétaire gère également les administrateurs. Chaque compte peut changer son propre mot de passe depuis son menu.

## Signalements et collaboration

**Signaler un problème** est accessible aux comptes connectés. Le formulaire demande un titre, un texte et une priorité de 1 à 5. Il accepte une capture facultative PNG, JPEG ou WebP de 5 Mo maximum. Les signalements et leurs images sont stockés en SQLite. Le propriétaire et les développeurs désignés y accèdent depuis leur menu.

### Modifications sur le serveur

1. Dans **Audit du site → Gérer les développeurs**, le propriétaire désigne les comptes de l’équipe. L’administrateur du serveur donne aux développeurs un accès SSH au dépôt Git de travail du serveur. Le service de production et le dépôt de travail doivent être séparés.
2. Chaque développeur travaille sur une branche de ce dépôt, puis soumet le SHA complet du commit dans **Révisions à déployer**. Les autres développeurs examinent le diff dans le dépôt du serveur avant d’approuver dans le site.
3. Un auteur actif peut déployer sans approbation s’il est le seul développeur actif. Avec 2 développeurs, il faut 1 approbation. À partir de 3, il en faut 2. Sans développeur actif, aucune nouvelle révision ne peut être proposée. Une nouvelle révision a son propre SHA et ses propres approbations.
4. L’opérateur du serveur lance la commande ci-dessous depuis une copie de confiance de la configuration de déploiement. Elle vérifie les approbations dans le conteneur actif, construit et teste le commit exact, puis revérifie les approbations avant de remplacer le conteneur.

```sh
sh deploy/deployer-revision.sh /chemin/du/depot-git-serveur SHA_COMPLET
```

Réserve l’accès Docker et les droits sur la configuration de production à l’opérateur. Les développeurs poussent leurs branches vers le dépôt de travail du serveur. Le flux de validation du site utilise les comptes du site.

### Installer Docker sur le serveur

Sur un serveur Debian ou Ubuntu, installe Docker Engine et le plugin Compose depuis le dépôt APT officiel. Si une ancienne installation est déjà présente, consulte la liste des paquets incompatibles dans le guide de ta distribution avant de modifier les paquets du serveur. [Guide Debian](https://docs.docker.com/engine/install/debian/) · [Guide Ubuntu](https://docs.docker.com/engine/install/ubuntu/)

Enregistre le dépôt officiel avec les commandes suivantes. Le premier bloc s’arrête si le système n’est pas Debian ou Ubuntu.

```sh
(
  set -eu
  . /etc/os-release
  case "$ID" in
    debian) distribution=debian; version=${VERSION_CODENAME:?} ;;
    ubuntu) distribution=ubuntu; version=${UBUNTU_CODENAME:-${VERSION_CODENAME:?}} ;;
    *) echo "Utilise le guide Docker de ta distribution." >&2; exit 1 ;;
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

Une fois ce bloc terminé avec succès, installe les paquets, démarre Docker et vérifie aussi la disponibilité de Compose.

```sh
sudo apt update
sudo apt install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo systemctl enable --now docker
sudo docker run --rm hello-world
sudo docker compose version
```

Les commandes de démarrage ci-dessous supposent que le compte de l’opérateur a déjà accès à Docker. Pour une installation manuelle avec un compte administrateur, tu peux les préfixer avec `sudo`. L’exécution via GitHub Actions utilise le compte de déploiement configuré sur le serveur.

### Démarrer le site avec Docker Compose

Pour la première installation, place une copie de confiance de l’application sur le serveur de production, avec le `Dockerfile`, `compose.yaml` et le dossier `deploy/`. Exécute les commandes depuis la racine de cette copie.

```sh
docker build --tag sharing-revisions-notes-site-local:initial .
docker compose up -d --wait --pull never
docker compose ps
curl -fsS -o /dev/null http://127.0.0.1:8000/accueil
```

### Déclencher un déploiement depuis GitHub

Le [workflow Docker](.github/workflows/docker.yml) reçoit uniquement le SHA. Il se connecte au serveur par SSH. Le serveur lit le code depuis son propre dépôt Git, vérifie les approbations dans le conteneur actif, construit l’image et lance les tests avant de remplacer le conteneur.

Crée une clé de déploiement dédiée. Dans `authorized_keys` du compte de déploiement, configure sa clé publique avec une commande forcée, en adaptant les deux chemins au serveur :

```text
restrict,command="sh /chemin/de/confiance/deploy/ssh-deploiement.sh /chemin/du/depot-git-serveur" ssh-ed25519 CLE_PUBLIQUE
```

Dans l’environnement GitHub Actions `production`, configure `DEPLOY_HOST`, `DEPLOY_USER`, `DEPLOY_SSH_KEY` et `DEPLOY_KNOWN_HOSTS`. La dernière valeur est l’entrée `known_hosts` du serveur obtenue depuis une source de confiance. Lance **Déploiement Docker du site** sur `main` avec le SHA approuvé.

Compose monte trois volumes persistants pour SQLite et la configuration locale, l’arborescence des fiches et les fichiers envoyés. Le port est accessible en local sur `127.0.0.1:8000`. Utilise un proxy HTTPS pour l’accès distant et active `JWT_COOKIE_SECURE=1` derrière celui-ci. Si l’ancien service utilise déjà le port, teste Docker avec un autre `SITE_PORT` avant la bascule. Migre la base et les fichiers existants depuis une sauvegarde cohérente avant de mettre le nouveau service en production. La sauvegarde des volumes et la bascule restent à la charge de l’opérateur.

Les versions locales validées sont étiquetées `sharing-revisions-notes-site-local:SHA_COMPLET`. Pour recréer un conteneur après ce déploiement, utilise le même `SITE_IMAGE` pour conserver la révision choisie.
