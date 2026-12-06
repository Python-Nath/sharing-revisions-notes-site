"""Account access and action checks. Roles are read from the database, so changes apply immediately."""

from flask import jsonify, redirect, request
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request

from internal.database.model import User, db
from internal.utils.http import error_response, safe_next_url, wants_html
from internal.utils.security import is_uuid
from internal.utils.presence import revoke_sessions


_PAGES_MOT_DE_PASSE = {
    "auth.mot_de_passe_page",
    "auth.changer_mot_de_passe",
    "auth.logout",
    "auth.logout_page",
    "auth.me",
    "auth.login",
    "auth.login_page",
    "static",
    "auth.static",
}


def enforce_first_password():
    """Keep the site restricted until this account chooses a first password."""
    try:
        verify_jwt_in_request(optional=True)
    except Exception:
        return None
    user = load_current_user()
    if user is None or user.is_ban or not user.must_change_password:
        return None
    if request.endpoint in _PAGES_MOT_DE_PASSE or request.path.startswith(("/static/", "/auth/static/", "/legal/")):
        return None
    if wants_html():
        return redirect("/auth/mot-de-passe")
    return jsonify({"error": "Choisis un nouveau mot de passe pour continuer."}), 403


def home_for_role(role):
    """Return the workspace URL for the role."""
    if role == "owner":
        return "/owner/audit"
    if role == "admin":
        return "/admin/dashboard"
    if role == "moderator":
        return "/moderator/dashboard"
    return "/users/dashboard"


def is_path_allowed(role, chemin):
    """Check access to a path. Public pages remain available and role-specific areas are separated."""
    if safe_next_url(chemin, None) is None:
        return False
    if chemin.startswith("/owner"):
        return role == "owner"
    if chemin.startswith("/admin"):
        return role in ("admin", "owner")
    if chemin.startswith("/moderator"):
        return role in ("moderator", "admin", "owner")
    if chemin.startswith("/users"):
        return role in ("user", "moderator", "admin", "owner")
    return True


def safe_role_destination(role, chemin):
    """Return an allowed post-login destination or the role’s workspace."""
    if chemin in ("", None, "/accueil", "/auth/login-page"):
        return home_for_role(role)
    if is_path_allowed(role, chemin):
        return chemin
    return home_for_role(role)


def can_manage_sheet(acteur, proprietaire):
    """Check whether an active account may edit or remove a sheet. Students can act only on their own sheets."""
    if acteur is None or proprietaire is None or acteur.is_ban:
        return False
    if acteur.id == proprietaire.id:
        return True
    return acteur.role in ("moderator", "admin", "owner")


def check_workspace_access():
    """Reject access to a different role’s workspace before the view is called."""
    if not request.path.startswith(("/users", "/moderator", "/admin", "/owner")):
        return None
    user = optional_user()
    if user is None:
        return None
    if is_path_allowed(user.role, request.path):
        return None
    if wants_html():
        return redirect(home_for_role(user.role))
    return jsonify({"error": "Accès refusé"}), 403


def load_current_user():
    """Return the account associated with the token, if it still exists."""
    identity = get_jwt_identity()
    if not identity:
        return None
    return db.session.get(User, identity)


def optional_user():
    """Return the account for a valid current token. Public pages still work for anonymous requests."""
    try:
        verify_jwt_in_request(optional=True)
    except Exception:
        return None
    identity = get_jwt_identity()
    if not identity or not is_uuid(identity):
        return None
    user = db.session.get(User, identity)
    if user is None or user.is_ban:
        return None
    return user


def require_user():
    """Return either the current account or an error response."""
    user = load_current_user()
    if user is None:
        return None, error_response("Compte introuvable", 404)
    if user.is_ban:
        return None, error_response("Compte suspendu", 403)
    return user, None


def require_roles(user, roles):
    """Require a listed role and redirect HTML requests to the account’s workspace when appropriate."""
    if user.role in roles:
        return None
    if wants_html():
        return redirect(home_for_role(user.role))
    return jsonify({"error": "Accès refusé"}), 403


def can_moderate(actor, target):
    """Apply the suspension hierarchy. Accounts cannot suspend themselves or the owner."""
    if actor.id == target.id or target.role == "owner":
        return False
    if actor.role == "owner":
        return True
    if actor.role == "admin":
        return target.role != "admin"
    if actor.role == "moderator":
        return target.role == "user"
    return False


def set_ban(actor, target_id, banned):
    """Suspend or reactivate the target account if permitted."""
    if not is_uuid(target_id):
        return jsonify({"error": "Compte introuvable"}), 404
    if actor.role not in ("admin", "moderator", "owner"):
        return jsonify({"error": "Accès refusé"}), 403

    target = db.session.get(User, target_id)
    if target is None:
        return jsonify({"error": "Compte introuvable"}), 404
    if not can_moderate(actor, target):
        return jsonify({"error": "Action non autorisée sur ce compte"}), 403

    target.is_ban = bool(banned)
    if banned:
        revoke_sessions(target.id)
    db.session.commit()
    message = "Compte suspendu" if banned else "Compte réactivé"
    return jsonify({"message": message}), 200


def set_role(actor, target_id, new_role):
    """Change another account’s role. Owner creation is handled by the dedicated CLI command."""
    if actor.role not in ("admin", "owner"):
        return jsonify({"error": "Accès refusé"}), 403
    if new_role not in ("user", "moderator", "admin"):
        return jsonify({"error": "Rôle inconnu"}), 400
    if not is_uuid(target_id):
        return jsonify({"error": "Compte introuvable"}), 404

    target = db.session.get(User, target_id)
    if target is None:
        return jsonify({"error": "Compte introuvable"}), 404
    if target.role == "owner":
        return jsonify({"error": "Le propriétaire ne peut pas être modifié"}), 403
    if actor.id == target.id:
        return jsonify({"error": "Tu ne peux pas modifier ton propre rôle"}), 403

    if actor.role != "owner" and (target.role == "admin" or new_role == "admin"):
        return jsonify({"error": "Seul le propriétaire gère les comptes administrateurs"}), 403

    # Preserve at least one administrator for account management.
    if target.role == "admin" and new_role != "admin":
        other_admins = User.query.filter(User.role == "admin", User.id != target.id).count()
        if other_admins < 1:
            return jsonify({"error": "Il doit rester au moins un administrateur"}), 409

    target.role = new_role
    db.session.commit()
    return jsonify({"message": "Rôle mis à jour", "role": new_role}), 200
