"""Moderation routes for sheet edits and removals, and student suspensions."""

from flask import Blueprint, jsonify, render_template, request
from flask_jwt_extended import jwt_required

from internal.utils.access import require_roles, require_user, set_ban
from internal.utils.recherche import search_accounts
from internal.utils.files import owner_of, public_metadata, read_metadata, remove_file, update_file
from internal.utils.http import error_response
from internal.utils.users import list_profiles, public_profile


# Page templates live in templates/ and browser scripts in static/.
moderator_bp = Blueprint("moderator", __name__, url_prefix="/moderator")


def _staff_only():
    """Require a moderator, administrator, or owner account."""
    user, error = require_user()
    if error:
        return None, error
    refused = require_roles(user, ("admin", "moderator", "owner"))
    if refused:
        return None, refused
    return user, None


@moderator_bp.route("/dashboard", methods=["GET"])
@jwt_required()
def dashboard():
    """Show the course browser and sheet moderation dashboard."""
    user, error = _staff_only()
    if error:
        return error
    return render_template(
        "staff_dashboard.html",
        profil=public_profile(user),
        prefix="/moderator",
        comptes_url="/moderator/comptes-page",
        titre="Espace modération",
    )


@moderator_bp.route("/comptes-page", methods=["GET"])
@jwt_required()
def comptes_page():
    """List accounts and provide a suspension action for students."""
    user, error = _staff_only()
    if error:
        return error
    return render_template(
        "comptes.html",
        profil=public_profile(user),
        comptes=list_profiles(),
        prefix="/moderator",
        peut_roles=False,
        titre="Comptes",
    )


@moderator_bp.route("/comptes/recherche", methods=["GET"])
@jwt_required()
def recherche_comptes():
    """Filter accounts by name, role, or status. Student accounts cannot access this endpoint."""
    _user, error = _staff_only()
    if error:
        return error
    resultat, erreur = search_accounts(request.args)
    if erreur:
        return jsonify({"error": erreur[0]}), erreur[1]
    return jsonify(resultat), 200


@moderator_bp.route("/dashboard/modify/<file_id>", methods=["GET"])
@jwt_required()
def modify_file(file_id):
    """Show the sheet editing form."""
    _user, error = _staff_only()
    if error:
        return error
    owner, owner_error = owner_of(file_id)
    if owner_error:
        return owner_error
    metadata = read_metadata(file_id)
    if metadata is None:
        return error_response("Fiche introuvable", 404)
    return render_template(
        "modifier.html",
        metadata=public_metadata(metadata),
        save_url=f"/moderator/dashboard/modify/save/{file_id}",
        retour_url="/moderator/dashboard",
        titre="Modérer une fiche",
    )


@moderator_bp.route("/dashboard/modify/save/<file_id>", methods=["POST"])
@jwt_required()
def save_modified_file(file_id):
    """Save a moderation edit without changing authorship."""
    _user, error = _staff_only()
    if error:
        return error
    owner, owner_error = owner_of(file_id)
    if owner_error:
        return owner_error
    return update_file(owner, file_id, request.form, request.files.get("file"), acteur=_user)


@moderator_bp.route("/dashboard/delete/<file_id>", methods=["DELETE"])
@jwt_required()
def delete_file(file_id):
    """Delete the sheet."""
    _user, error = _staff_only()
    if error:
        return error
    return remove_file(_user, file_id)


@moderator_bp.route("/dashboard/ban/<user_id>", methods=["POST"])
@jwt_required()
def ban_user(user_id):
    """Suspend a student while protecting staff accounts."""
    user, error = _staff_only()
    if error:
        return error
    return set_ban(user, user_id, True)


@moderator_bp.route("/dashboard/unban/<user_id>", methods=["POST"])
@jwt_required()
def unban_user(user_id):
    """Reactivate a student account."""
    user, error = _staff_only()
    if error:
        return error
    return set_ban(user, user_id, False)
