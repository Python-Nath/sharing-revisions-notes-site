"""Application entry point. The browser scripts call the same Flask routes as HTML navigation. Public URLs retain their original paths."""

import os
from io import BytesIO
import secrets
from tempfile import NamedTemporaryFile
from datetime import timedelta
from pathlib import Path

from flask import Flask, jsonify, redirect, render_template, request, send_file
from flask_jwt_extended import JWTManager, get_jwt_identity, jwt_required
from flask_jwt_extended.exceptions import JWTExtendedException
from werkzeug.exceptions import HTTPException

from sqlalchemy import text

from internal.admin.routes import admin_bp
from internal.auth.routes import auth_bp
from internal.database.migration import register_storage_commands, seed_courses
from internal.database.model import User, db
from internal.fiches.routes import fiches_bp
from internal.info.routes import info_bp
from internal.legal.routes import legal_bp
from internal.moderator.routes import moderator_bp
from internal.owner.routes import owner_bp
from internal.users.routes import users_bp
from internal.community.routes import community_bp
from internal.owner.configuration import config_bp
from internal.utils.site_config import counted_download, preferences, register_config_commands
from internal.contact.routes import contact_bp
from internal.utils.files import remember_download, resolve_download, store_upload
from internal.utils.updates import register_update_commands
from internal.utils.http import error_response, redirect_to_login, wants_html


def _load_secret():
    """Return the JWT signing key from the environment or an atomically created private file. The local file keeps sessions valid across restarts."""
    from_env = os.environ.get("JWT_SECRET_KEY")
    if from_env:
        return from_env

    folder = Path(os.environ.get("SITE_DATA_DIR", Path(__file__).parent / "instance")).resolve()
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    secret_file = folder / "jwt_secret"
    if not secret_file.exists():
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=folder) as pending:
            pending.write(secrets.token_urlsafe(64))
            pending.flush()
            try:
                os.link(pending.name, secret_file)
            except FileExistsError:
                pass

    if secret_file.stat().st_mode & 0o077:
        secret_file.chmod(0o600)
    saved = secret_file.read_text(encoding="utf-8").strip()
    if not saved:
        raise RuntimeError("Le fichier jwt_secret est vide. Restaurez la clé ou supprimez le fichier pour la renouveler.")
    return saved


def create_app():
    """Configure Flask, the database, and HTTP protections."""
    data_dir = Path(os.environ.get("SITE_DATA_DIR", Path(__file__).parent / "instance")).resolve()
    app = Flask(__name__, instance_path=str(data_dir), static_folder="static", template_folder="templates")
    secret = _load_secret()

    # 100 MB, matching the Nginx client_max_body_size limit.
    app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024
    app.secret_key = secret
    app.config["JWT_SECRET_KEY"] = secret
    app.config["JWT_ALGORITHM"] = "HS256"
    # Limit a signed-in study session to eight hours.
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=8)
    app.config["JWT_TOKEN_LOCATION"] = ["cookies"]
    # Allow local HTTP. Set JWT_COOKIE_SECURE=1 when serving over HTTPS.
    app.config["JWT_COOKIE_SECURE"] = os.environ.get("JWT_COOKIE_SECURE", "0") == "1"
    app.config["JWT_COOKIE_SAMESITE"] = "Lax"
    app.config["JWT_COOKIE_CSRF_PROTECT"] = True
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URI", "sqlite:///users.db")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.json.ensure_ascii = False

    jwt = JWTManager(app)
    db.init_app(app)

    with app.app_context():
        db.create_all()
        # Apply column migrations before querying the owner records.
        migrate_first_password()
        migrate_comment_correction()
        enforce_single_owner()
        seed_courses()
        db.session.commit()

    @jwt.token_in_blocklist_loader
    def token_revoked(_header, payload):
        """Reject tokens for revoked sessions, deleted accounts, and suspended accounts."""
        from internal.utils.presence import is_session_revoked

        user = db.session.get(User, payload.get("sub"))
        if user is None or user.is_ban:
            return True
        return is_session_revoked(payload.get("jti"))

    @app.before_request
    def check_site_pause():
        """Allow only the owner to keep using the site while it is suspended."""
        from internal.utils.site_gate import block_if_site_paused

        return block_if_site_paused()

    @app.before_request
    def require_first_password():
        """Require the first password change before opening the rest of the site."""
        from internal.utils.access import enforce_first_password

        return enforce_first_password()

    @app.before_request
    def enforce_workspace_access():
        """Keep students out of moderator, administrator, and owner areas."""
        from internal.utils.access import check_workspace_access

        return check_workspace_access()

    @jwt.unauthorized_loader
    def missing_token(reason):
        if wants_html():
            return redirect_to_login()
        if "csrf" in str(reason).lower():
            return jsonify({"error": "Jeton de sécurité manquant. Recharge la page."}), 401
        return jsonify({"error": "Connexion requise"}), 401

    @jwt.invalid_token_loader
    def invalid_token(_reason):
        if wants_html():
            return redirect_to_login()
        return jsonify({"error": "Session invalide"}), 401

    @jwt.expired_token_loader
    def expired_token(_header, _payload):
        if wants_html():
            return redirect_to_login()
        return jsonify({"error": "Session expirée"}), 401

    @jwt.revoked_token_loader
    def revoked_token(_header, _payload):
        if wants_html():
            return redirect_to_login()
        return jsonify({"error": "Compte suspendu ou indisponible"}), 401

    @app.context_processor
    def active_appearance():
        from internal.utils.access import optional_user
        from internal.utils.appearance import account_theme

        from internal.utils.i18n import template_language

        user = optional_user()
        return {"theme_actif": account_theme(user) or preferences()["theme"], **template_language(user)}

    @app.after_request
    def security_headers(response):
        """Add response headers that limit sniffing, framing, and referrer disclosure."""
        record_session_activity()
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "same-origin"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; img-src 'self' data:; style-src 'self'; "
            "script-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
        )
        if request.path.startswith(("/users", "/admin", "/moderator", "/auth", "/owner", "/fiches", "/contact", "/communaute")):
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.errorhandler(404)
    def not_found(_error):
        return error_response("Page introuvable", 404)

    @app.errorhandler(413)
    def too_large(_error):
        return error_response("Fichier trop volumineux (100 Mo maximum).", 413)

    @app.errorhandler(Exception)
    def unexpected(error):
        # Flask prefers specific HTTP and JWT error handlers when available.
        if isinstance(error, JWTExtendedException):
            # Fallback for token errors without a more specific handler.
            if wants_html():
                return redirect_to_login()
            if "csrf" in str(error).lower():
                return jsonify({"error": "Jeton de sécurité manquant. Recharge la page."}), 401
            return jsonify({"error": "Session invalide"}), 401
        if isinstance(error, HTTPException):
            message = {
                400: "Requête invalide.",
                405: "La méthode n’est pas autorisée pour cette page.",
            }.get(error.code, error.description or "Erreur")
            return error_response(message, error.code or 500)
        app.logger.exception("Erreur interne")
        return error_response("Erreur interne", 500)

    @app.route("/")
    def root():
        """Redirect the root URL to the home page."""
        return redirect("/accueil")

    @app.route("/accueil")
    def accueil():
        """Show the main page for browsing, reading, and publishing sheets."""
        return render_template("index.html")

    @app.route("/upload/<matiere>/<classe>/<specialite>", methods=["POST"])
    @jwt_required()
    def upload_file(matiere, classe, specialite):
        """Publish a sheet under the signed-in account."""
        user = db.session.get(User, get_jwt_identity())
        if user is None:
            return jsonify({"error": "Compte introuvable"}), 404
        if user.is_ban:
            return jsonify({"error": "Compte suspendu"}), 403
        return store_upload(
            user,
            matiere,
            classe,
            specialite,
            request.files.get("file"),
            request.form.get("title"),
            request.form.get("desc"),
        )

    @app.route("/download/<matiere>/<classe>/<specialite>/<file_id>", methods=["GET"])
    @jwt_required(optional=True)
    def download_file(matiere, classe, specialite, file_id):
        """Send the document as an attachment, available without signing in. Use a sanitized name and a neutral content type."""
        found, error = resolve_download(matiere, classe, specialite, file_id)
        if error:
            return error

        body, original_filename, cache = found
        if request.method == "GET":
            counted_download(file_id)
        identity = get_jwt_identity()
        if identity and request.method == "GET":
            user = db.session.get(User, identity)
            if user is not None and not user.is_ban:
                remember_download(user, file_id, cache)

        db.session.commit()
        response = send_file(
            BytesIO(body),
            as_attachment=True,
            download_name=original_filename,
            mimetype="application/octet-stream",
        )
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response

    app.register_blueprint(info_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(moderator_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(owner_bp)
    app.register_blueprint(fiches_bp)
    app.register_blueprint(legal_bp)
    app.register_blueprint(contact_bp)
    app.register_blueprint(community_bp)
    app.register_blueprint(config_bp)
    register_config_commands(app)
    register_storage_commands(app)
    register_update_commands(app)
    return app


def enforce_single_owner():
    """Keep the oldest owner and prevent a second one. Run the required column migrations before querying the SQLite user table."""
    migrate_first_password()
    proprietaires = (
        User.query.filter_by(role="owner")
        .order_by(User.created_at.asc(), User.id.asc())
        .all()
    )
    for extra in proprietaires[1:]:
        extra.role = "admin"
    if len(proprietaires) > 1:
        db.session.commit()
    if db.engine.url.get_backend_name() != "sqlite":
        return
    db.session.execute(text(
        "CREATE UNIQUE INDEX IF NOT EXISTS uq_un_seul_proprietaire "
        "ON users (role) WHERE role = 'owner'"
    ))
    db.session.commit()


def migrate_comment_correction():
    """Add the corrected column to databases created before correction tracking."""
    if db.engine.url.get_backend_name() != "sqlite":
        return
    lignes = db.session.execute(text("PRAGMA table_info(comments)")).all()
    if not lignes or any(ligne[1] == "corrected" for ligne in lignes):
        return
    db.session.execute(text(
        "ALTER TABLE comments ADD COLUMN corrected BOOLEAN NOT NULL DEFAULT 0"
    ))
    db.session.commit()


def migrate_first_password():
    """Add first-password tracking to older databases. Require a change for new accounts while leaving existing passwords usable."""
    if db.engine.url.get_backend_name() != "sqlite":
        return
    lignes = db.session.execute(text("PRAGMA table_info(users)")).all()
    if not lignes or any(ligne[1] == "must_change_password" for ligne in lignes):
        return
    db.session.execute(text(
        "ALTER TABLE users ADD COLUMN must_change_password BOOLEAN NOT NULL DEFAULT 0"
    ))
    db.session.commit()


def record_session_activity():
    """Record activity after a request has verified its session token."""
    from flask_jwt_extended import get_jwt

    from internal.utils.presence import touch_session

    try:
        claims = get_jwt()
    except Exception:
        return
    jti = claims.get("jti") if claims else None
    if not jti or request.endpoint in ("static", "auth.static"):
        return
    try:
        touch_session(jti)
    except Exception:
        app.logger.exception("Suivi de présence impossible")


app = create_app()


if __name__ == "__main__":
    # Keep the network-facing development debugger disabled.
    app.run(host="0.0.0.0", port=8000, debug=False, use_reloader=False)
