"""Synchronise la règle de révision du dépôt depuis l'espace propriétaire."""

import os

import requests

REPOSITORY = "Python-Nath/sharing-revisions-notes-site"
RULESET_NAME = "Révision par les développeurs"


def required_reviews(developer_count):
    return min(2, max(0, developer_count - 1))


def sync_review_rules(developer_count):
    """Met à jour notre ruleset en conservant les autres règles du dépôt."""
    token = os.environ.get("GITHUB_REPOSITORY_ADMIN_TOKEN")
    if not token:
        return "Configure GITHUB_REPOSITORY_ADMIN_TOKEN sur le serveur pour appliquer la règle GitHub.", 503

    url = f"https://api.github.com/repos/{REPOSITORY}/rulesets"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
    }
    policy = {
        "name": RULESET_NAME,
        "target": "branch",
        "enforcement": "active",
        "bypass_actors": [],
        "conditions": {"ref_name": {"include": ["refs/heads/main"], "exclude": []}},
        "rules": [
            {
                "type": "pull_request",
                "parameters": {
                    "required_approving_review_count": required_reviews(developer_count),
                    "dismiss_stale_reviews_on_push": True,
                    "require_code_owner_review": False,
                    "require_last_push_approval": False,
                    "required_review_thread_resolution": False,
                    "allowed_merge_methods": ["merge", "squash", "rebase"],
                },
            },
            {"type": "deletion"},
            {"type": "non_fast_forward"},
        ],
    }
    try:
        # Chercher aussi au-delà de la première page pour garder l'opération idempotente.
        next_url = url
        params = {"includes_parents": "false", "per_page": 100}
        existing_id = None
        while next_url:
            response = requests.get(next_url, headers=headers, params=params, timeout=8)
            response.raise_for_status()
            existing = next((rule for rule in response.json() if rule["name"] == RULESET_NAME), None)
            if existing:
                existing_id = int(existing["id"])
                break
            next_url = response.links.get("next", {}).get("url")
            params = None
            if next_url and not next_url.startswith(url + "?"):
                return "GitHub a renvoyé un lien de pagination inattendu.", 502

        if existing_id is None:
            response = requests.post(url, headers=headers, json=policy, timeout=8)
        else:
            response = requests.put(f"{url}/{existing_id}", headers=headers, json=policy, timeout=8)
        response.raise_for_status()
    except requests.HTTPError as error:
        return f"GitHub a refusé la synchronisation (HTTP {error.response.status_code}).", 502
    except (requests.RequestException, KeyError, TypeError, ValueError):
        return "Impossible de joindre GitHub ou de lire sa réponse.", 502
    return None
