"""Owner-only audit, session information, and site-wide suspension controls."""

from flask import Blueprint, jsonify, render_template, request
from flask_jwt_extended import jwt_required

from internal.utils.access import require_roles, require_user
from internal.utils.audit import collecter_audit
from internal.utils.site_gate import definir_suspension
from internal.utils.updates import demander_mise_a_jour
from internal.utils.users import public_profile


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
    """Render the audit, with initial metrics embedded in the response."""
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
    """Return the current report for refreshing the page without navigation."""
    _user, error = _owner_only()
    if error:
        return error
    return jsonify(collecter_audit()), 200


@owner_bp.route("/site", methods=["POST"])
@jwt_required()
def basculer_site():
    """Pause or resume the site using the boolean value in the suspendu field."""
    user, error = _owner_only()
    if error:
        return error
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get("suspendu"), bool):
        return jsonify({"error": "Indique suspendu avec true ou false."}), 400
    definir_suspension(data["suspendu"], user.username)
    return jsonify(collecter_audit()), 200


@owner_bp.post("/mise-a-jour")
@jwt_required()
def lancer_mise_a_jour():
    _, error = _owner_only()
    if error:
        return error
    demander_mise_a_jour()
    return jsonify(message="Mise à jour demandée. Le serveur va reconstruire le site."), 202
