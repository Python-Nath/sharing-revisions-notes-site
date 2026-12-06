"""Login and logout. The HttpOnly cookie contains the signed token. JavaScript reads only the separate CSRF cookie for writes."""

import time

from flask import Blueprint, current_app, jsonify, render_template, request, url_for
from flask_jwt_extended import (
    create_access_token,
    get_jwt,
    get_jwt_identity,
    jwt_required,
    set_access_cookies,
    unset_jwt_cookies,
)
from werkzeug.security import check_password_hash, generate_password_hash

from sqlalchemy.dialects.sqlite import insert

from internal.database.model import Appearance, LanguagePreference, LoginFailure, User, db
from internal.utils.access import safe_role_destination, home_for_role, require_user
from internal.utils.appearance import THEMES, account_theme
from internal.utils.http import safe_next_url
from internal.utils.i18n import LANGUAGES, account_language, translate
from internal.utils.presence import close_session, open_session, revoke_sessions
from internal.utils.site_gate import lire_etat
from internal.utils.site_config import preferences, setting
from internal.utils.users import public_profile


auth_bp = Blueprint(
    "auth",
    __name__,
    url_prefix="/auth",
    template_folder=".",
    static_folder="static",
)

# Verify a dummy hash for an unknown username to reduce timing differences.
_DUMMY_HASH = generate_password_hash("mot-de-passe-inutilisable")
_WINDOW_SECONDS = 600


def _max_attempts():
    """Return the maximum failures allowed per username in a ten-minute window."""
    import os

    try:
        return max(1, int(os.environ.get("LOGIN_MAX_ATTEMPTS", "8")))
    except ValueError:
        return 8


def _attempt_key(username):
    return (username or "").strip().lower()[:80]


def login_blocked(username):
    """Check recent failures for a username. Limiting by username avoids blocking everyone behind a shared school IP address."""
    return LoginFailure.query.filter(
        LoginFailure.username == _attempt_key(username),
        LoginFailure.occurred_at > time.time() - _WINDOW_SECONDS,
    ).count() >= _max_attempts()


def login_failed(username):
    """Record a failed login and purge expired attempts."""
    now = time.time()
    LoginFailure.query.filter(LoginFailure.occurred_at <= now - _WINDOW_SECONDS).delete()
    db.session.add(LoginFailure(username=_attempt_key(username), occurred_at=now))
    db.session.commit()


def login_succeeded(username):
    """Clear this username’s failures after successful login."""
    LoginFailure.query.filter_by(username=_attempt_key(username)).delete()
    db.session.commit()


def etat_tentatives():
    """Summarize usernames currently tracked and blocked."""
    recent = (
        db.session.query(LoginFailure.username, db.func.count())
        .filter(LoginFailure.occurred_at > time.time() - _WINDOW_SECONDS)
        .group_by(LoginFailure.username)
        .order_by(LoginFailure.username)
        .all()
    )
    plafond = _max_attempts()
    return {"bloques": [key for key, count in recent if count >= plafond], "suivis": len(recent)}


@auth_bp.route("/login", methods=["POST"])
def login():
    """Verify the credentials and set the session cookies."""
    request.max_content_length = 16 * 1024
    data = request.get_json(silent=True) or {}
    if not isinstance(data, dict):
        return jsonify({"error": "Un objet JSON est requis"}), 400

    username = data.get("username")
    password = data.get("password")
    if not isinstance(username, str) or not isinstance(password, str):
        return jsonify({"error": "Identifiant ou mot de passe incorrect"}), 401

    username = username.strip()
    # Reject oversized credentials before running the password hash.
    if not username or len(username) > 80 or not password or len(password) > 200:
        return jsonify({"error": "Identifiant ou mot de passe incorrect"}), 401

    if login_blocked(username):
        return jsonify({"error": "Trop de tentatives. Réessaie dans quelques minutes."}), 429

    user = User.query.filter_by(username=username).first()
    password_ok = check_password_hash(user.password if user else _DUMMY_HASH, password)
    if user is None or not password_ok:
        login_failed(username)
        return jsonify({"error": "Identifiant ou mot de passe incorrect"}), 401

    if user.is_ban:
        return jsonify({"error": "Compte suspendu"}), 403

    if lire_etat()["suspended"] and user.role != "owner":
        return jsonify({"error": "Le site est suspendu."}), 503

    initial = user.role == "owner" and setting("initial_setup", False)
    login_succeeded(username)
    token = create_access_token(identity=user.id)
    agent = request.headers.get("User-Agent") or ""
    open_session(user.id, token, agent)
    if user.must_change_password:
        accueil = "/auth/mot-de-passe"
    else:
        accueil = "/owner/configuration" if initial else safe_role_destination(user.role, data.get("next"))
    response = jsonify({
        "message": "Connexion réussie",
        "role": user.role,
        "username": user.username,
        "home": accueil,
        "theme_a_choisir": not initial and account_theme(user) is None,
        "must_change_password": bool(user.must_change_password),
    })
    set_access_cookies(response, token)
    return response, 200


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def me():
    """Return the signed-in identity used by the navigation menu."""
    user, error = require_user()
    if error:
        return error
    profile = public_profile(user)
    profile["theme"] = account_theme(user)
    profile["language"] = account_language(user)
    profile["initial_setup"] = user.role == "owner" and setting("initial_setup", False)
    return jsonify(profile), 200


@auth_bp.route("/login-page", methods=["GET"])
def login_page():
    """Show the sign-in form and pass a sanitized return path to the script."""
    next_url = safe_next_url(request.args.get("next"), "/accueil")
    return render_template(
        "login/login.html",
        next_url=next_url,
        site_suspendu=lire_etat()["suspended"],
    )


@auth_bp.route("/logout-page", methods=["GET"])
@jwt_required()
def logout_page():
    """Show the confirmation page before ending the session."""
    user, error = require_user()
    if error:
        return error
    return render_template(
        "logout/logout.html",
        user=public_profile(user),
        retour=home_for_role(user.role),
    )


def _refus_mot_de_passe(user, actuel, nouveau, confirmation):
    """Return None when the new password is allowed to replace the current one."""
    if not isinstance(actuel, str) or not isinstance(nouveau, str) or not isinstance(confirmation, str):
        return "Indique le mot de passe actuel et le nouveau.", 400
    if len(actuel) > 200 or len(nouveau) > 200 or "\x00" in nouveau:
        return "Mot de passe invalide.", 400
    if login_blocked(user.username):
        return "Trop de tentatives. Réessaie dans quelques minutes.", 429
    if not check_password_hash(user.password, actuel):
        login_failed(user.username)
        return "Mot de passe actuel incorrect.", 401
    if nouveau != confirmation:
        return "Les deux nouveaux mots de passe ne sont pas identiques.", 400
    if len(nouveau) < 10:
        return "Le nouveau mot de passe doit faire au moins 10 caractères.", 400
    if nouveau == actuel:
        return "Choisis un mot de passe différent de l'actuel.", 400
    if nouveau.casefold() == user.username.casefold():
        return "Le mot de passe ne peut pas être l'identifiant.", 400
    return None


@auth_bp.route("/mot-de-passe", methods=["GET"])
@jwt_required()
def mot_de_passe_page():
    """Show the required first-password form or the voluntary change form."""
    user, error = require_user()
    if error:
        return error
    return render_template(
        "mot-de-passe/mot-de-passe.html",
        obligatoire=bool(user.must_change_password),
        retour=safe_role_destination(user.role, request.args.get("next")),
    )


@auth_bp.route("/mot-de-passe", methods=["POST"])
@jwt_required()
def changer_mot_de_passe():
    """Verify the current password and save the replacement."""
    request.max_content_length = 16 * 1024
    user, error = require_user()
    if error:
        return error
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Un objet JSON est requis"}), 400
    refus = _refus_mot_de_passe(
        user,
        data.get("actuel"),
        data.get("nouveau"),
        data.get("confirmation"),
    )
    if refus:
        message, code = refus
        return jsonify({"error": message}), code
    user.password = generate_password_hash(data.get("nouveau"))
    user.must_change_password = False
    revoke_sessions(user.id, sauf_jti=get_jwt()["jti"])
    db.session.commit()
    login_succeeded(user.username)
    initial = user.role == "owner" and setting("initial_setup", False)
    return jsonify({
        "message": "Mot de passe mis à jour",
        "home": "/owner/configuration" if initial else safe_role_destination(user.role, data.get("next")),
        "theme_a_choisir": not initial and account_theme(user) is None,
        "must_change_password": False,
    }), 200


@auth_bp.route("/logout", methods=["POST"])
@jwt_required()
def logout():
    """Clear JWT and CSRF cookies and close the tracked session."""
    get_jwt_identity()
    try:
        close_session(get_jwt().get("jti"))
    except Exception:
        current_app.logger.exception("Fermeture de session impossible")
    response = jsonify({"message": "Déconnexion réussie"})
    unset_jwt_cookies(response)
    return response, 200


@auth_bp.route("/parametres", methods=["GET", "POST"])
@jwt_required()
def parametres():
    """Show available themes and save the signed-in account’s preference."""
    user, error = require_user()
    if error:
        return error
    current = account_theme(user)
    next_url = safe_role_destination(user.role, request.values.get("next"))
    if request.method == "GET":
        return render_template(
            "parametres.html", themes=THEMES, theme=current or preferences()["theme"],
            premier_choix=current is None, retour=next_url, langues=LANGUAGES,
        )

    theme = request.form.get("theme")
    if theme not in THEMES:
        return jsonify(error="Choisis l’un des thèmes proposés."), 400
    statement = insert(Appearance).values(user_id=user.id, theme=theme)
    db.session.execute(statement.on_conflict_do_update(
        index_elements=[Appearance.user_id], set_={"theme": theme},
    ))
    db.session.commit()
    if current is None:
        return jsonify(redirect=next_url)
    return jsonify(message="Thème enregistré.")


@auth_bp.post("/parametres/langue")
@jwt_required()
def changer_langue():
    user, error = require_user()
    if error:
        return error
    language = request.form.get("language")
    if language not in LANGUAGES:
        return jsonify(error=translate("Choisis l’une des langues proposées.")), 400
    statement = insert(LanguagePreference).values(user_id=user.id, language=language)
    db.session.execute(statement.on_conflict_do_update(
        index_elements=[LanguagePreference.user_id], set_={"language": language},
    ))
    db.session.commit()
    response = jsonify(redirect=url_for("auth.parametres", next=request.form.get("next")))
    response.set_cookie(
        "fiches_langue", language, max_age=31536000, httponly=True,
        secure=current_app.config["JWT_COOKIE_SECURE"], samesite="Lax",
    )
    return response
