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
- Choix du thème à la première connexion et dans les paramètres. **Papier** reprend les couleurs historiques, **Azur** propose une palette claire et **Nuit** une palette sombre. Le choix suit le compte sur ses appareils.
- Langue de l’interface dans **Paramètres → Langue**. Choisis **Français**, **English**, **Español**, **Deutsch** ou **Italiano**, puis enregistre. Le choix suit le compte et le navigateur le mémorise pour la page de connexion. Les menus, les formulaires, les aides, les messages d’erreur, les audits et les pages légales suivent la langue choisie. Les noms des cours prédéfinis sont traduits à l’écran, avec les mêmes identifiants. Les fiches, les commentaires et les signalements conservent leur texte d’origine.

## Architecture

Flask sert les pages HTML et l’API. Une seule base SQLite, `instance/users.db`, conserve les comptes, les séances, les cours, les fiches et leurs documents, les étoiles, les commentaires, les signalements et leur image, les approbations et la suspension du site. Le seul dossier de données est `instance/`. Il conserve aussi la clé JWT locale quand le service ne la reçoit pas dans son environnement.

- `app.py` initialise Flask, la base et les protections de session.
- `database/` contient les modèles, le catalogue initial des cours et les outils de reprise.
- `auth/`, `users/`, `moderator/`, `admin/`, `owner/`, `contact/` et `fiches/` regroupent les fonctionnalités.
- `templates/` et `static/` fournissent les pages, les scripts et le style.
- [Notice d’installation et de migration](#installer-docker-sur-le-serveur) pour Docker et GitHub Actions.

## Développement

```sh
python3 -m venv venv
venv/bin/python -m pip install -r requirements.txt
venv/bin/python -m flask --app app creer-proprietaire
venv/bin/python -m flask --app app run --port 8000
```

Le catalogue des cours est créé au démarrage. Pour une base de démonstration isolée, `init_users.py` crée des comptes de test. Pour lancer les tests :

```sh
venv/bin/python tests/test_flows.py
```

La documentation du projet se consulte aussi directement dans `documentation/index.html`.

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

Pour une installation neuve, récupère le dépôt sur le serveur. Pour un site existant, utilise plutôt la procédure [Reprendre un ancien site](#reprendre-un-ancien-site) avant de démarrer le service.

```sh
git clone git@github.com:Python-Nath/sharing-revisions-notes-site.git
cd sharing-revisions-notes-site
docker build --tag sharing-revisions-notes-site-local:initial .
docker compose run --rm --no-deps site flask --app app creer-proprietaire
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

Dans l’environnement GitHub Actions `production`, configure `DEPLOY_HOST`, `DEPLOY_USER`, `DEPLOY_SSH_KEY` et `DEPLOY_KNOWN_HOSTS`. La dernière valeur est l’entrée `known_hosts` du serveur obtenue depuis une source de confiance. Récupère le code dans le dépôt de travail du serveur avec `git fetch origin main`, soumets le SHA dans le site et recueille les approbations. Lance ensuite **Déploiement Docker du site** sur `main` avec ce SHA. Le workflow **Tests Docker** construit l’image et vérifie les parcours sur GitHub.

Compose monte un seul volume nommé `instance` dans le dossier `/app/instance`. La base et la clé de session locale y sont conservées lors du remplacement du conteneur. Le port est accessible en local sur `127.0.0.1:8000`. Utilise un proxy HTTPS pour l’accès distant et active `JWT_COOKIE_SECURE=1` derrière celui-ci. Si l’ancien service utilise déjà le port, teste Docker avec un autre `SITE_PORT` avant la bascule. Migre la base et les fichiers existants depuis une sauvegarde cohérente avant de mettre le nouveau service en production. La sauvegarde des volumes et la bascule restent à la charge de l’opérateur.

Les versions locales validées sont étiquetées `sharing-revisions-notes-site-local:SHA_COMPLET`. Pour recréer un conteneur après ce déploiement, utilise le même `SITE_IMAGE` pour conserver la révision choisie.


### Reprendre un ancien site

1. Sur le serveur, arrête les écritures sur l’ancien site. Prépare une copie de sauvegarde cohérente hors du nouveau dépôt. Elle contient `instance/users.db` (ou la base personnalisée, copiée sous ce nom), `matiere/`, `uploads/` et, s’ils existent, `instance/site_status.json` et `contact_message/`. Le compte du conteneur, UID 10001, doit pouvoir lire les fichiers de la sauvegarde.
2. Clone le dépôt récent dans un nouveau dossier et construis l’image. Avec un volume Docker neuf et le service arrêté, lance ces commandes depuis ce dossier. Remplace la valeur de `ancienne_copie` par le chemin absolu de la sauvegarde.

```sh
ancienne_copie=/chemin/absolu/vers/sauvegarde
docker build --tag sharing-revisions-notes-site-local:initial .
docker compose run --rm --no-deps -v "$ancienne_copie:/ancien:ro" site \
  python database/restore_legacy.py /ancien/instance/users.db /app/instance/users.db
docker compose run --rm --no-deps -v "$ancienne_copie:/ancien:ro" site \
  flask --app app importer-ancien-site /ancien
docker compose up -d --wait --pull never
docker compose ps
```

3. Vérifie la connexion avec un compte existant, ouvre une ancienne fiche et télécharge son document. Vérifie aussi les commentaires et l’audit. Les sessions peuvent demander une nouvelle connexion si une nouvelle clé JWT a été générée. Avec le port 8000 déjà pris, utilise un port temporaire dans `.env`, par exemple `SITE_PORT=8001`, avant de changer la cible du proxy.

La restauration refuse d’écraser une base. Si l’import signale un document manquant ou des métadonnées invalides, corrige une copie de la sauvegarde et relance uniquement la commande d’import. L’import conserve les sources et ignore les fiches déjà reprises.

### Sauvegarde et retour en arrière

Conserve une copie du dossier de données du volume Docker pendant un arrêt du service ou utilise l’API de sauvegarde SQLite. Garde aussi la version Docker déployée et la configuration du proxy. Pour revenir à l’installation précédente après une migration, repointe le proxy vers l’ancien service et redémarre celui-ci à partir de ses données sauvegardées. Les écritures effectuées dans le nouveau service après la bascule nécessitent une reprise séparée.
