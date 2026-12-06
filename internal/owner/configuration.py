"""Paramètres du site et assistant de première connexion."""

from flask import Blueprint, jsonify, render_template, request, url_for
from flask_jwt_extended import jwt_required
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash

from internal.database.model import Appearance, LanguagePreference, User, db
from internal.owner.routes import _owner_only
from internal.utils.appearance import THEMES
from internal.utils.i18n import LANGUAGES
from internal.utils.site_config import cleanup_candidates, preferences, set_setting, setting, usage_percent

config_bp = Blueprint("configuration", __name__, url_prefix="/owner")


@config_bp.route("/configuration", methods=["GET", "POST"])
@jwt_required()
def configure():
    actor, error = _owner_only()
    if error:
        return error
    initial = setting("initial_setup", False)
    if request.method == "GET":
        return render_template("site_configuration.html", preferences=preferences(), initial=initial,
                               themes=THEMES, languages=LANGUAGES)

    theme, language = request.form.get("theme"), request.form.get("language")
    warning = request.form.get("warning", type=int)
    critical = request.form.get("critical", type=int)
    if theme not in THEMES or language not in LANGUAGES or not (
        warning is not None and critical is not None and 1 <= warning < critical <= 100
    ):
        return jsonify(error="Choisis un thème, une langue et deux seuils croissants entre 1 et 100."), 400
    if initial:
        usernames = request.form.getlist("username")
        passwords = request.form.getlist("password")
        roles = request.form.getlist("role")
        if not (len(usernames) == len(passwords) == len(roles) <= 20):
            return jsonify(error="Ajoute entre 0 et 20 comptes."), 400
        accounts = []
        for username, password, role in zip(usernames, passwords, roles, strict=True):
            username = username.strip()
            if not username and not password:
                continue
            if not (0 < len(username) <= 80 and 10 <= len(password) <= 200 and
                    password.casefold() != username.casefold() and role in ("user", "moderator", "admin")):
                return jsonify(error="Indique un identifiant, un rôle et un mot de passe provisoire valide."), 400
            accounts.append(User(
                username=username, name=username, surname="", role=role,
                password=generate_password_hash(password), must_change_password=True,
            ))
        db.session.add_all(accounts)

    try:
        set_setting("preferences", dict(theme=theme, language=language, warning=warning, critical=critical))
        if initial:
            db.session.merge(Appearance(user_id=actor.id, theme=theme))
            db.session.merge(LanguagePreference(user_id=actor.id, language=language))
            set_setting("initial_setup", False)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(error="Cet identifiant est déjà utilisé."), 409
    return jsonify(redirect=url_for("owner.audit_page"))


@config_bp.get("/stockage")
@jwt_required()
def storage():
    _, error = _owner_only()
    if error:
        return error
    used = usage_percent()
    config = preferences()
    return render_template("storage.html", used=used, preferences=config,
                           candidates=cleanup_candidates() if used >= config["critical"] else None)
