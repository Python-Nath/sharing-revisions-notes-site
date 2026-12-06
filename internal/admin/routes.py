"""Administrator routes for account and sheet management."""

from flask import Blueprint, jsonify, render_template, request, url_for
from flask_jwt_extended import jwt_required
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash

from internal.auth.routes import login_succeeded
from internal.database.model import Sheet, User, db

from internal.utils.access import can_moderate, require_roles, require_user, set_ban, set_role
from internal.utils.files import owner_of, public_metadata, read_metadata, remove_file, update_file
from internal.utils.http import error_response
from internal.utils.presence import revoke_sessions
from internal.utils.recherche import search_accounts
from internal.utils.users import list_profiles, public_profile


# Page templates live in templates/ and browser scripts in static/.
admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def _admin_only():
    """Require a signed-in administrator or owner."""
    user, error = require_user()
    if error:
        return None, error
    refused = require_roles(user, ("admin", "owner"))
    if refused:
        return None, refused
    return user, None


@admin_bp.route("/dashboard", methods=["GET"])
@jwt_required()
def dashboard():
    """Show the course browser and sheet moderation dashboard."""
    user, error = _admin_only()
    if error:
        return error
    return render_template(
        "staff_dashboard.html",
        profil=public_profile(user),
        prefix="/admin",
        comptes_url="/admin/comptes-page",
        titre="Espace administration",
    )


@admin_bp.route("/comptes-page", methods=["GET"])
@jwt_required()
def comptes_page():
    """List accounts with role changes and suspensions."""
    user, error = _admin_only()
    if error:
        return error
    return render_template(
        "comptes.html",
        profil=public_profile(user),
        comptes=list_profiles(),
        prefix="/admin",
        peut_roles=True,
        titre="Comptes",
    )


@admin_bp.route("/comptes/recherche", methods=["GET"])
@jwt_required()
def recherche_comptes():
    """Filter accounts by name, role, or status for authorized staff."""
    _user, error = _admin_only()
    if error:
        return error
    resultat, erreur = search_accounts(request.args)
    if erreur:
        return jsonify({"error": erreur[0]}), erreur[1]
    return jsonify(resultat), 200


@admin_bp.route("/dashboard/modify/<file_id>", methods=["GET"])
@jwt_required()
def modify_file(file_id):
    """Show the sheet editor regardless of who authored the sheet."""
    user, error = _admin_only()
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
        save_url=f"/admin/dashboard/modify/save/{file_id}",
        retour_url="/admin/dashboard",
        titre="Modérer une fiche",
    )


@admin_bp.route("/dashboard/modify/save/<file_id>", methods=["POST"])
@jwt_required()
def save_modified_file(file_id):
    """Save a moderation edit while preserving the original author."""
    _user, error = _admin_only()
    if error:
        return error
    owner, owner_error = owner_of(file_id)
    if owner_error:
        return owner_error
    return update_file(owner, file_id, request.form, request.files.get("file"), acteur=_user)


@admin_bp.route("/dashboard/delete/<file_id>", methods=["DELETE"])
@jwt_required()
def delete_file(file_id):
    """Delete a sheet and remove it from its author’s account."""
    _user, error = _admin_only()
    if error:
        return error
    return remove_file(_user, file_id)


@admin_bp.route("/dashboard/ban/<user_id>", methods=["POST"])
@jwt_required()
def ban_user(user_id):
    """Suspend a student or moderator and revoke active sessions."""
    user, error = _admin_only()
    if error:
        return error
    return set_ban(user, user_id, True)


@admin_bp.route("/dashboard/unban/<user_id>", methods=["POST"])
@jwt_required()
def unban_user(user_id):
    """Reactivate a suspended account."""
    user, error = _admin_only()
    if error:
        return error
    return set_ban(user, user_id, False)


@admin_bp.route("/dashboard/role/<user_id>", methods=["POST"])
@jwt_required()
def change_role(user_id):
    """Set the role to student, moderator, or administrator when permitted."""
    user, error = _admin_only()
    if error:
        return error
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Un objet JSON est requis"}), 400
    return set_role(user, user_id, data.get("role"))


@admin_bp.route("/comptes/creer", methods=["GET", "POST"])
@admin_bp.route("/comptes/<user_id>/modifier", methods=["GET", "POST"])
@jwt_required()
def compte_formulaire(user_id=None):
    """Create an account or update its identity and temporary password."""
    actor, error = _admin_only()
    if error:
        return error

    account = None
    if user_id is not None:
        account = db.session.get(User, user_id)
        if account is None:
            return error_response("Compte introuvable", 404)
        if not can_moderate(actor, account):
            return error_response("Action non autorisée sur ce compte", 403)

    if request.method == "GET":
        return render_template("compte_formulaire.html", compte=account, proprietaire=actor.role == "owner")

    name = request.form.get("name", "").strip()
    surname = request.form.get("surname", "").strip()
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    if not (0 < len(name) <= 100 and 0 < len(surname) <= 100 and 0 < len(username) <= 80):
        return jsonify(error="Renseigne le prénom, le nom et un identifiant valide."), 400
    if (account is None or password) and (not 10 <= len(password) <= 200 or password.casefold() == username.casefold()):
        return jsonify(error="Choisis un mot de passe provisoire de 10 à 200 caractères, différent de l’identifiant."), 400

    if account is None:
        role = request.form.get("role", "user")
        roles = ("user", "moderator", "admin") if actor.role == "owner" else ("user", "moderator")
        if role not in roles:
            return jsonify(error="Rôle non autorisé."), 403
        account = User(role=role)
        db.session.add(account)

    identity_changed = account.id is not None and account.username != username
    if identity_changed or (account.id is not None and password):
        revoke_sessions(account.id)
    account.name = name
    account.surname = surname
    account.username = username
    if identity_changed:
        for sheet in Sheet.query.filter_by(owner_id=account.id):
            sheet.metadata_json = {**sheet.metadata_json, "author": username}
    if password:
        account.password = generate_password_hash(password)
        account.must_change_password = True
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(error="Cet identifiant est déjà utilisé."), 409
    if password:
        login_succeeded(username)
    return jsonify(message="Compte enregistré.", redirect=url_for("admin.comptes_page"))
