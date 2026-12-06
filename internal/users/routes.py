"""Student workspace for browsing uploads and downloads and editing or deleting owned sheets."""

from flask import Blueprint, jsonify, render_template, request
from flask_jwt_extended import jwt_required

from internal.utils.access import require_user
from internal.utils.audit_perso import collecter_audit_perso
from internal.utils.etoiles import annotate_stars
from internal.utils.files import files_from_cache, owner_of, read_metadata, remove_file, update_file
from internal.utils.files import public_metadata
from internal.utils.http import error_response
from internal.utils.security import is_uuid
from internal.utils.users import public_profile


# Page templates live in templates/ and browser scripts in static/.
users_bp = Blueprint("users", __name__, url_prefix="/users")


@users_bp.route("/dashboard", methods=["GET"])
@jwt_required()
def dashboard():
    """Show sent and downloaded sheets in the personal dashboard."""
    user, error = require_user()
    if error:
        return error

    uploaded = annotate_stars(files_from_cache(user.uploaded_files), user)
    uploaded = [fiche for fiche in uploaded if fiche.get("author") == user.username]
    downloaded = annotate_stars(files_from_cache(user.download_ids), user)
    return render_template(
        "user_dashboard.html",
        profil=public_profile(user, include_status=True),
        envoyes=uploaded,
        telecharges=downloaded,
    )


@users_bp.route("/audit", methods=["GET"])
@jwt_required()
def audit_page():
    """Report only the sheets associated with the current account."""
    user, error = require_user()
    if error:
        return error
    return render_template(
        "audit_perso.html",
        profil=public_profile(user),
        audit=collecter_audit_perso(user),
        titre="Audit de mes fiches",
    )


@users_bp.route("/audit.json", methods=["GET"])
@jwt_required()
def audit_json():
    """Return fresh personal metrics for the same account without reloading the page."""
    user, error = require_user()
    if error:
        return error
    return jsonify(collecter_audit_perso(user)), 200


@users_bp.route("/dashboard/modify/<file_id>", methods=["GET"])
@jwt_required()
def modify_file(file_id):
    """Show the editor for a sheet owned by the student."""
    user, error = require_user()
    if error:
        return error
    if not is_uuid(file_id) or file_id not in (user.uploaded_files or []):
        return error_response("Fiche introuvable", 404)

    owner, owner_error = owner_of(file_id)
    if owner_error:
        return owner_error
    if owner.id != user.id:
        return error_response("Accès refusé", 403)

    metadata = read_metadata(file_id)
    if metadata is None:
        return error_response("Fiche introuvable", 404)

    return render_template(
        "modifier.html",
        metadata=public_metadata(metadata),
        save_url=f"/users/dashboard/modify/save/{file_id}",
        retour_url="/users/dashboard",
        titre="Modifier ma fiche",
    )


@users_bp.route("/dashboard/modify/save/<file_id>", methods=["POST"])
@jwt_required()
def save_modified_file(file_id):
    """Save an edit from the sheet form."""
    user, error = require_user()
    if error:
        return error
    return update_file(user, file_id, request.form, request.files.get("file"), acteur=user)


@users_bp.route("/dashboard/delete/<file_id>", methods=["DELETE"])
@jwt_required()
def delete_file(file_id):
    """Delete a sheet owned by the student."""
    user, error = require_user()
    if error:
        return error
    return remove_file(user, file_id)
