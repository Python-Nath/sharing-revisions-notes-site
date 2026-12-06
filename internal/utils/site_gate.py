"""Interrupteur du site, réservé au propriétaire.

L’état de suspension est enregistré dans SQLite.
Tant que le site est suspendu, seul le propriétaire passe. La connexion reste
ouverte pour qu'il puisse revenir réactiver.
"""

from datetime import datetime, timezone

from flask import jsonify, render_template, request
from sqlalchemy.dialects.sqlite import insert

from internal.database.model import SiteSetting, db
from internal.utils.http import wants_html


_ENDPOINTS_OUVERTS = {
    "auth.login",
    "auth.login_page",
    "auth.logout",
    "auth.logout_page",
    "auth.me",
    "static",
    "auth.static",
}


def _ouvert():
    return {"suspended": False, "since": None, "by": None}


def lire_etat():
    row = db.session.get(SiteSetting, "suspension")
    return row.value if row is not None else _ouvert()


def definir_suspension(suspendu, username):
    actuel = lire_etat()
    if suspendu and actuel["suspended"]:
        return actuel
    etat = _ouvert()
    if suspendu:
        etat = {
            "suspended": True,
            "since": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
            "by": username or "",
        }
    statement = insert(SiteSetting).values(key="suspension", value=etat)
    db.session.execute(statement.on_conflict_do_update(index_elements=["key"], set_={"value": etat}))
    db.session.commit()
    return etat


def _date_lisible(iso):
    if not isinstance(iso, str) or len(iso) < 16:
        return None
    # 2026-10-19T17:36:00Z -> 19/10/2026 17:36 UTC
    try:
        jour, heure = iso[:10], iso[11:16]
        annee, mois, numero = jour.split("-")
        return f"{numero}/{mois}/{annee} {heure} UTC"
    except ValueError:
        return None


def _est_proprietaire():
    """Vrai si le cookie courant est un propriétaire non suspendu.

    Une erreur de jeton ne bloque pas la requête : l'appelant décide ensuite.
    """
    from flask_jwt_extended import get_jwt, verify_jwt_in_request

    from internal.database.model import User, db

    try:
        verify_jwt_in_request(optional=True)
        claims = get_jwt()
    except Exception:
        return False
    user_id = claims.get("sub") if claims else None
    if not user_id:
        return False
    user = db.session.get(User, user_id)
    return user is not None and user.role == "owner" and not user.is_ban


def bloquer_si_suspendu():
    """Réponse 503 si le site est en pause, sinon None pour laisser passer."""
    etat = lire_etat()
    if not etat["suspended"]:
        return None
    if request.endpoint in _ENDPOINTS_OUVERTS or request.path.startswith(("/static/", "/legal/")):
        return None
    if _est_proprietaire():
        return None
    if wants_html():
        return render_template("suspendu.html", depuis=_date_lisible(etat.get("since"))), 503
    return jsonify({"error": "Le site est suspendu."}), 503
