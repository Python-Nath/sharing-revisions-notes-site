"""Audit du propriétaire : chiffres du site, sessions, et interruption du service.

Les administrateurs ne voient pas cette page. Eux aussi sont coupés quand le
site est suspendu.
"""

import re

from flask import Blueprint, jsonify, render_template, request, url_for
from flask_jwt_extended import jwt_required
from sqlalchemy.exc import IntegrityError

from database.model import Developer, User, db

from utils.access import require_roles, require_user
from utils.audit import collecter_audit
from utils.github_reviews import REPOSITORY, required_reviews, sync_review_rules
from utils.site_gate import definir_suspension
from utils.users import public_profile


owner_bp = Blueprint("owner", __name__, url_prefix="/owner")


def _owner_only():
    user, error = require_user()
    if error:
        return None, error
    refused = require_roles(user, ("owner",))
    if refused:
        return None, refused
    return user, None


@owner_bp.route("/audit", methods=["GET"])
@jwt_required()
def audit_page():
    """Page d'audit. Les chiffres sont aussi dans la réponse, pour le premier affichage."""
    user, error = _owner_only()
    if error:
        return error
    return render_template(
        "audit.html",
        profil=public_profile(user),
        audit=collecter_audit(),
        titre="Audit du site",
    )


@owner_bp.route("/audit.json", methods=["GET"])
@jwt_required()
def audit_json():
    """Même relevé, pour actualiser la page sans la recharger."""
    _user, error = _owner_only()
    if error:
        return error
    return jsonify(collecter_audit()), 200


@owner_bp.route("/site", methods=["POST"])
@jwt_required()
def basculer_site():
    """Suspend ou réactive le site. Le corps est {"suspendu": true|false}."""
    user, error = _owner_only()
    if error:
        return error
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get("suspendu"), bool):
        return jsonify({"error": "Indique suspendu avec true ou false."}), 400
    definir_suspension(data["suspendu"], user.username)
    return jsonify(collecter_audit()), 200


@owner_bp.route("/developpeurs", methods=["GET", "POST"])
@jwt_required()
def developers_page():
    _owner, error = _owner_only()
    if error:
        return error
    active_count = Developer.query.join(User).filter(User.is_ban.is_(False)).count()
    if request.method == "GET":
        return render_template(
            "developpeurs.html",
            comptes=User.query.order_by(User.username).all(),
            developpeurs={dev.user_id: dev.github_login for dev in Developer.query.all()},
            validations=required_reviews(active_count),
            repository=REPOSITORY,
        )

    action = request.form.get("action")
    if action == "synchroniser":
        failure = sync_review_rules(active_count)
        if failure:
            message, status = failure
            return jsonify(error=message), status
        return jsonify(message="Règle GitHub mise à jour.")

    account = db.session.get(User, request.form.get("user_id", ""))
    if account is None:
        return jsonify(error="Compte introuvable."), 404
    developer = db.session.get(Developer, account.id)
    if action == "retirer":
        if developer:
            db.session.delete(developer)
    elif action == "attribuer":
        login = request.form.get("github_login", "").strip().lower()
        if not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,37}[a-z0-9])?", login) or "--" in login:
            return jsonify(error="Indique un identifiant GitHub valide."), 400
        if developer is None:
            developer = Developer(user_id=account.id)
            db.session.add(developer)
        developer.github_login = login
    else:
        return jsonify(error="Action non reconnue."), 400
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(error="Cet identifiant GitHub est déjà attribué."), 409
    return jsonify(redirect=url_for("owner.developers_page"))
