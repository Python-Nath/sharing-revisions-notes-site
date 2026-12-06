# Sharing Revisions Notes Site

[![Tests Docker](https://github.com/Python-Nath/sharing-revisions-notes-site/actions/workflows/test-docker.yml/badge.svg)](https://github.com/Python-Nath/sharing-revisions-notes-site/actions/workflows/test-docker.yml)
[![Étoiles GitHub](https://img.shields.io/github/stars/Python-Nath/sharing-revisions-notes-site)](https://github.com/Python-Nath/sharing-revisions-notes-site/stargazers)
[![Dernière version](https://img.shields.io/github/v/release/Python-Nath/sharing-revisions-notes-site)](https://github.com/Python-Nath/sharing-revisions-notes-site/releases)
[![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)](#développement)

**Un site auto-hébergé pour publier, rechercher et partager des fiches de révision.**

[Installation Docker](#installer-docker-sur-le-serveur) · [Aperçu du site](docs/apercu.md) · [Documentation](https://python-nath.github.io/sharing-revisions-notes-site/) · [Exécutables Linux](#exécutables-linux)

![Catalogue des fiches en thème Azur](docs/apercu/theme-azur.jpg)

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
- Choix du thème à la première connexion et dans les paramètres. **Papier** reprend les couleurs historiques, **Azur** propose une palette claire et **Nuit** une palette sombre. Le choix suit le compte sur ses appareils.
- Langue de l’interface dans **Paramètres → Langue**. Choisis **Français**, **English**, **Español**, **Deutsch** ou **Italiano**, puis enregistre. Le choix suit le compte et le navigateur le mémorise pour la page de connexion. Les menus, les formulaires, les aides, les messages d’erreur, les audits et les pages légales suivent la langue choisie. Les noms des cours prédéfinis sont traduits à l’écran, avec les mêmes identifiants. Les fiches, les commentaires et les signalements conservent leur texte d’origine.

## Modération et stockage

- Les membres peuvent signaler un compte par son identifiant ou une fiche depuis son menu. L’équipe traite les signalements selon la hiérarchie des rôles et peut envoyer un avertissement, classer le dossier ou suspendre le compte. Depuis **Modération et messages**, elle peut également envoyer un message privé à un compte. Le destinataire le retrouve dans **Messages**.
- Dès **70 %** de disque utilisé, le contrôle du serveur envoie une demande de ménage aux membres qui ont publié des fiches. Chaque épisode de saturation déclenche un seul envoi. À partir de **90 %**, **Audit → Stockage** présente les fiches les moins étoilées, puis les moins téléchargées.
- Le propriétaire règle les seuils dans **Configuration du site**. Le classement aide à décider quelles fiches examiner. SQLite réutilise l’espace libéré à l’intérieur de sa base après suppression. Une maintenance SQLite distincte peut être nécessaire pour réduire la taille du fichier sur le disque.

## Architecture

Flask sert les pages HTML et l’API. Une seule base SQLite, `instance/users.db`, conserve les comptes, les sessions, les cours, les fiches et leurs documents, les étoiles, les commentaires, les signalements avec leurs images, ainsi que l’état de suspension du site. Le seul dossier de données est `instance/`. Il conserve aussi la clé JWT locale quand le service ne la reçoit pas dans son environnement.

- `app.py` initialise Flask, la base et les protections de session.
- `internal/database/` contient les modèles, le catalogue initial des cours et les outils de reprise.
- `internal/auth/`, `internal/users/`, `internal/moderator/`, `internal/admin/`, `internal/owner/`, `internal/contact/` et `internal/fiches/` regroupent les fonctionnalités.
- `templates/` et `static/` fournissent les pages, les scripts et le style.
- [Notice d’installation et de migration](#installer-docker-sur-le-serveur) pour Docker et GitHub Actions.

## Développement

```sh
python3 -m venv venv
venv/bin/python -m pip install -r requirements.txt
venv/bin/python -m flask --app app creer-proprietaire
venv/bin/python -m flask --app app run --port 8000
```

Le catalogue des cours est créé au démarrage. Pour lancer les tests :

```sh
venv/bin/python tests/test_flows.py
```

La documentation du projet se consulte aussi directement dans `documentation/index.html`.

## Gestion des comptes

Ouvre **Administration → Comptes → Créer un compte** pour saisir le nom, le prénom, l’identifiant et un mot de passe provisoire. Dans le tableau, **Modifier le compte** permet de corriger l’identité et de réinitialiser le mot de passe. La réinitialisation ferme les sessions suivies et impose un changement de mot de passe à la connexion suivante.

Les administrateurs gèrent les élèves et les modérateurs. Le propriétaire gère également les administrateurs. Chaque compte peut changer son propre mot de passe depuis son menu.

Dans le tableau des comptes, ouvre **Changer le rôle**, choisis le nouveau rôle, puis clique sur **Enregistrer**. Sur les navigateurs compatibles, la liste reprend les couleurs du thème et met en évidence le rôle sélectionné. Le sélecteur reste utilisable au clavier et conserve l’affichage natif sur les autres navigateurs.

## Signalements

**Signaler un problème** est accessible aux comptes connectés. Le formulaire demande un titre, un texte et une priorité de 1 à 5. Il accepte une capture facultative PNG, JPEG ou WebP de 5 Mo maximum. Les signalements et leurs images sont stockés en SQLite. Le propriétaire les consulte depuis **Signalements** dans son menu.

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

### Installer et démarrer le site

Pour un site existant, commence par [Reprendre un ancien site](#reprendre-un-ancien-site). Pour une installation neuve, depuis le compte serveur qui peut utiliser Docker et lire le dépôt GitHub :

```sh
git clone git@github.com:Python-Nath/sharing-revisions-notes-site.git
cd sharing-revisions-notes-site
sh init-server.sh
docker compose exec site flask --app app creer-proprietaire
curl -fsS -o /dev/null http://127.0.0.1:8000/accueil
```

La commande de création du propriétaire demande le mot de passe en saisie masquée. Utilise un mot de passe provisoire. À sa première connexion, le propriétaire choisit son mot de passe définitif, puis configure le thème et la langue par défaut, les seuils de disque et jusqu’à 20 premiers comptes. D’autres comptes peuvent être créés ensuite depuis Administration.

Le script construit et teste l’image avant de démarrer le site. Il installe ensuite un minuteur systemd qui vérifie GitHub après le démarrage du serveur, puis toutes les minutes. Le compte du service doit pouvoir faire un `git fetch` sans interaction, y compris si le dépôt utilise SSH. Les données restent dans le volume Docker `instance`.

### Mises à jour

Quand le minuteur détecte un nouveau commit sur `main`, il construit et teste son image avant de remplacer le conteneur. S’il ne démarre pas correctement, le script rétablit l’image précédente. Depuis **Audit du site → Pilotage → Forcer la mise à jour**, le propriétaire peut demander une reconstruction sans cache et un redémarrage, même si le commit est le même. La demande est traitée au prochain passage du minuteur et reste en attente si le déploiement échoue.

```sh
systemctl status fiches-revisions-update.timer
journalctl -u fiches-revisions-update.service -n 50
```

L’image est mise à jour à partir de GitHub. Les scripts et la configuration installés sur l’hôte restent sous le contrôle de l’opérateur. Pour actualiser ces fichiers, récupère la version de confiance dans le dossier du serveur, puis relance `sh init-server.sh`.

### Déploiement manuel depuis GitHub (facultatif)

Le [workflow Docker](.github/workflows/docker.yml) reçoit uniquement le SHA. Il se connecte au serveur par SSH. Le serveur vérifie que le commit appartient à la branche GitHub `main` récupérée sur le serveur, construit son image et lance les tests avant de remplacer le conteneur.

Crée une clé de déploiement dédiée. Dans `authorized_keys` du compte de déploiement, configure sa clé publique avec une commande forcée, en adaptant les deux chemins au serveur :

```text
restrict,command="sh /chemin/de/confiance/deploy/ssh-deploiement.sh /chemin/du/depot-git-serveur" ssh-ed25519 CLE_PUBLIQUE
```

Dans l’environnement GitHub Actions `production`, configure `DEPLOY_HOST`, `DEPLOY_USER`, `DEPLOY_SSH_KEY` et `DEPLOY_KNOWN_HOSTS`. La dernière valeur est l’entrée `known_hosts` du serveur obtenue depuis une source de confiance. Récupère la branche GitHub sur le serveur avec `git fetch origin main` (dans un clone configuré pour suivre `origin/main`). Lance ensuite **Déploiement Docker du site** sur `main` avec le SHA complet du commit. Pour un déploiement depuis le serveur, utilise `sh deploy/deployer-revision.sh /chemin/du/depot-git-serveur SHA_COMPLET`. Le workflow **Tests Docker** construit l’image et vérifie les parcours sur GitHub.

Compose monte un seul volume nommé `instance` dans le dossier `/app/instance`. La base et la clé de session locale y sont conservées lors du remplacement du conteneur. Le port est accessible en local sur `127.0.0.1:8000`. Utilise un proxy HTTPS pour l’accès distant et active `JWT_COOKIE_SECURE=1` derrière celui-ci. Si l’ancien service utilise déjà le port, teste Docker avec un autre `SITE_PORT` avant la bascule. Migre la base et les fichiers existants depuis une sauvegarde cohérente avant de mettre le nouveau service en production. La sauvegarde des volumes et la bascule restent à la charge de l’opérateur.

Chaque image validée porte le SHA complet du commit. Le tag par défaut de Compose suit le dernier déploiement réussi. Le fichier `deploy/nginx.conf` sert d’exemple de configuration pour le proxy local.


### Reprendre un ancien site

1. Sur le serveur, arrête les écritures sur l’ancien site. Prépare une copie de sauvegarde cohérente hors du nouveau dépôt. Elle contient `instance/users.db` (ou la base personnalisée, copiée sous ce nom), `matiere/`, `uploads/` et, s’ils existent, `instance/site_status.json` et `contact_message/`. Le compte du conteneur, UID 10001, doit pouvoir lire les fichiers de la sauvegarde.
2. Clone le dépôt récent dans un nouveau dossier et construis l’image. Avec un volume Docker neuf et le service arrêté, lance ces commandes depuis ce dossier. Remplace la valeur de `ancienne_copie` par le chemin absolu de la sauvegarde.

```sh
ancienne_copie=/chemin/absolu/vers/sauvegarde
docker build --tag sharing-revisions-notes-site-local:initial .
docker compose run --rm --no-deps -v "$ancienne_copie:/ancien:ro" site \
  python -m internal.database.restore_legacy /ancien/instance/users.db /app/instance/users.db
docker compose run --rm --no-deps -v "$ancienne_copie:/ancien:ro" site \
  flask --app app importer-ancien-site /ancien
docker compose up -d --wait --pull never
docker compose ps
```

3. Vérifie la connexion avec un compte existant, ouvre une ancienne fiche et télécharge son document. Vérifie aussi les commentaires et l’audit. Les sessions peuvent demander une nouvelle connexion si une nouvelle clé JWT a été générée. Avec le port 8000 déjà pris, utilise un port temporaire dans `.env`, par exemple `SITE_PORT=8001`, avant de changer la cible du proxy. Une fois la reprise vérifiée, lance `sh init-server.sh` pour activer aussi les mises à jour automatiques.

La restauration refuse d’écraser une base. Si l’import signale un document manquant ou des métadonnées invalides, corrige une copie de la sauvegarde et relance uniquement la commande d’import. L’import conserve les sources et ignore les fiches déjà reprises.

### Sauvegarde et retour en arrière

Conserve une copie du dossier de données du volume Docker pendant un arrêt du service ou utilise l’API de sauvegarde SQLite. Garde aussi la version Docker déployée et la configuration du proxy. Pour revenir à l’installation précédente après une migration, repointe le proxy vers l’ancien service et redémarre celui-ci à partir de ses données sauvegardées. Les écritures effectuées dans le nouveau service après la bascule nécessitent une reprise séparée.


## Sécurité

Les modifications de comptes sont protégées par le contrôle des rôles et un jeton CSRF.
Après un changement de mot de passe, les autres sessions du compte sont fermées. Une
suspension révoque toutes les sessions, même si le compte est réactivé par la suite.
Les échecs de connexion sont comptés dans SQLite sur dix minutes, entre tous les workers.
Pour signaler une vulnérabilité, contacte le mainteneur en privé avant toute publication.

## Exécutables Linux

Les [releases GitHub](https://github.com/Python-Nath/sharing-revisions-notes-site/releases) peuvent fournir deux distributions autonomes Linux x86-64, générées avec PyInstaller et Nuitka. Décompresse l’archive choisie, puis exécute :

```sh
./fiches-pyinstaller-linux-x86_64 --data-dir ./instance creer-proprietaire
./fiches-pyinstaller-linux-x86_64 --data-dir ./instance --port 8000
```

Le mot de passe provisoire est demandé dans le terminal. Termine la configuration à la première connexion. Pour surveiller le disque hors de Docker, planifie la commande `verifier-stockage` du binaire via ton ordonnanceur. Les fichiers de compilation et leurs vérifications sont décrits dans [packaging/](packaging/README.md).
