# Shell scripts, deployment and CI

Run deployment commands from a supervised checkout on the server. Familiarize yourself with the [installation and migration guide](../../README.md#install-docker-on-the-server) before changing an existing service.

| Entry point | Inputs and side effects |
| --- | --- |
| [init-server.sh](../../init-server.sh) | Checks Docker, Compose and flock, fetches the remote main branch and deploys its revision. Writes and enables a systemd service and timer. The service uses the account that ran installation |
| [mettre-a-jour.sh](../../deploy/mettre-a-jour.sh) | Invoked by systemd on the host. Reads the active revision, runs the storage check, fetches main and deploys changes. A queued owner request forces a rebuild and is cleared after successful deployment |
| [deployer-revision.sh](../../deploy/deployer-revision.sh) | Takes a repository path, full commit SHA and optional `--forcer`. Validates the revision against fetched `origin/main`, locks the repository, archives the source, builds the image and runs flow tests. It starts the new image with a health check and attempts to restore the previous image if startup fails |
| [ssh-deploiement.sh](../../deploy/ssh-deploiement.sh) | Intended as an SSH forced command. Accepts the configured checkout as its own argument and forwards the SSH-supplied revision to the same deployment script |
| [build.sh](../../packaging/build.sh) | Builds one standalone Linux executable with PyInstaller or Nuitka. Includes templates, static files, course defaults, translations and binary/runtime imports |
| [smoke.sh](../../packaging/smoke.sh) | Starts an executable against a temporary directory, initializes a test owner, reads pages and static files, verifies the database and stops the server on exit |
| [launcher.py](../../packaging/launcher.py) | Chooses an instance directory, bind address and port, then runs the packaged web server or delegates trailing CLI arguments to Flask |

## Flask commands

- `creer-proprietaire` initializes the first owner with a temporary password. The deployment path prompts for the password without echoing it.
- `importer-ancien-site` imports legacy sheet data into a restored database using an explicit source path.
- `verifier-stockage` measures physical space and sends notifications when the warning threshold is crossed.
- `demande-mise-a-jour` reads a queued owner request. `terminer-mise-a-jour` clears the completed request using its identifier.

## Continuous integration

- [Docker tests](../../.github/workflows/test-docker.yml) run the flow suite inside the image. They also launch Compose and check that the web service and persistent database start.
- [Docker deployment](../../.github/workflows/docker.yml) is manually dispatched on main. It validates the supplied SHA and uses an SSH key with trusted known hosts.
- [Linux releases](../../.github/workflows/release.yml) run the flow and executable smoke tests for both builders before publishing the archives and SHA-256 manifest.

The Compose file binds the website to localhost on the host side and mounts one instance volume. Production HTTPS is normally configured at the reverse proxy. The scripts update the container independently of the files installed under systemd on the host.
