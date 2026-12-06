"""Modèle des comptes.

Les fichiers eux-mêmes restent dans uploads/ et matiere/.
Ici on ne garde que l'identité, le rôle, et la liste des fiches liées au compte.
"""

import uuid

from flask_sqlalchemy import SQLAlchemy


db = SQLAlchemy()


def generate_uuid():
    """Identifiant de compte, distinct de l'identifiant d'une fiche."""
    return str(uuid.uuid4())


class User(db.Model):
    """Un élève, un modérateur, un administrateur ou le propriétaire."""

    __tablename__ = "users"

    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    name = db.Column(db.String(100), nullable=False)
    surname = db.Column(db.String(100), nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=False)
    # Hash Werkzeug, jamais le mot de passe en clair.
    password = db.Column(db.String(200), nullable=False)
    # user, moderator, admin ou owner. La valeur est relue à chaque requête.
    # Un index unique empêche d'enregistrer deux propriétaires.
    role = db.Column(db.String(20), nullable=False, default="user")
    is_ban = db.Column(db.Boolean, nullable=False, default=False)
    # Vrai tant que le compte n'a pas choisi son mot de passe lui-même.
    must_change_password = db.Column(db.Boolean, nullable=False, default=True)
    # Listes JSON : SQLAlchemy appelle list() et dict() pour chaque nouvelle ligne.
    download_ids = db.Column(db.JSON, nullable=True, default=list)
    download_metadatas = db.Column(db.JSON, nullable=True, default=dict)
    uploaded_files = db.Column(db.JSON, nullable=True, default=list)
    uploaded_metadatas = db.Column(db.JSON, nullable=True, default=dict)
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    updated_at = db.Column(db.DateTime, server_default=db.func.now(), onupdate=db.func.now())

    def __repr__(self):
        return f"<User {self.username}>"


class LoginFailure(db.Model):
    """Échec d’authentification partagé entre les workers du serveur."""

    __tablename__ = "login_failures"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), nullable=False, index=True)
    occurred_at = db.Column(db.Float, nullable=False, index=True)


class Presence(db.Model):
    """Session ouverte : un jeton émis à la connexion, jusqu'à expiration ou déconnexion.

    Sert à l'audit du propriétaire. Le jti est celui du JWT, pas un second secret.
    """

    __tablename__ = "presences"

    jti = db.Column(db.String(36), primary_key=True)
    user_id = db.Column(db.String(36), nullable=False, index=True)
    created_at = db.Column(db.DateTime, nullable=False)
    last_seen = db.Column(db.DateTime, nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False, index=True)
    user_agent = db.Column(db.String(240), nullable=False, default="")
    revoked = db.Column(db.Boolean, nullable=False, default=False)


class Star(db.Model):
    """Une étoile d'un compte sur une fiche. Une seule par couple compte/fiche."""

    __tablename__ = "stars"
    __table_args__ = (
        db.UniqueConstraint("user_id", "file_id", name="uq_etoile_compte_fiche"),
    )

    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    user_id = db.Column(db.String(36), nullable=False, index=True)
    file_id = db.Column(db.String(36), nullable=False, index=True)
    created_at = db.Column(db.DateTime, nullable=False)


class Comment(db.Model):
    """Retour sur une fiche.

    audience : auteur (tous les élèves), equipe (modération), les_deux.
    status : ouvert, puis pris par une seule personne, puis valide.
    """

    __tablename__ = "comments"
    __table_args__ = (
        db.CheckConstraint(
            "audience IN ('auteur', 'equipe', 'les_deux')",
            name="ck_commentaire_audience",
        ),
        db.CheckConstraint(
            "status IN ('ouvert', 'pris', 'valide')",
            name="ck_commentaire_statut",
        ),
    )

    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    file_id = db.Column(db.String(36), nullable=False, index=True)
    author_id = db.Column(db.String(36), nullable=False, index=True)
    audience = db.Column(db.String(20), nullable=False)
    body = db.Column(db.String(2000), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="ouvert")
    handler_id = db.Column(db.String(36), nullable=True, index=True)
    # Vrai quand la personne qui suit le commentaire a ensuite modifié la fiche.
    corrected = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False)
    updated_at = db.Column(db.DateTime, nullable=False)


class IssueReport(db.Model):
    """Signalement privé avec une capture facultative."""

    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    author_id = db.Column(db.String(36), nullable=False)
    title = db.Column(db.String(100), nullable=False)
    message = db.Column(db.String(4000), nullable=False)
    priority = db.Column(db.Integer, db.CheckConstraint("priority BETWEEN 1 AND 5"), nullable=False)
    image = db.Column(db.LargeBinary)
    image_type = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())


class Course(db.Model):
    """Catégorie disponible, même quand elle ne contient aucune fiche."""

    subject = db.Column(db.String(100), primary_key=True)
    school_class = db.Column(db.String(100), primary_key=True)
    speciality = db.Column(db.String(100), primary_key=True)


class Sheet(db.Model):
    """Fiche et document conservés dans la même transaction SQLite."""

    id = db.Column(db.String(36), primary_key=True)
    owner_id = db.Column(db.String(36), db.ForeignKey("users.id"), index=True)
    subject = db.Column(db.String(100), nullable=False)
    school_class = db.Column(db.String(100), nullable=False)
    speciality = db.Column(db.String(100), nullable=False)
    metadata_json = db.Column(db.JSON, nullable=False)
    size = db.Column(db.Integer, nullable=False)
    body = db.deferred(db.Column(db.LargeBinary, nullable=False))
    updated_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now(), onupdate=db.func.now())
    __table_args__ = (
        db.Index("ix_sheet_course", "subject", "school_class", "speciality"),
    )


class SiteSetting(db.Model):
    key = db.Column(db.String(50), primary_key=True)
    value = db.Column(db.JSON, nullable=False)


class Appearance(db.Model):
    """Le thème choisi par un compte, partagé avec ses autres appareils."""

    user_id = db.Column(db.String(36), db.ForeignKey("users.id"), primary_key=True)
    theme = db.Column(db.String(16), nullable=False)


class LanguagePreference(db.Model):
    """Langue de l’interface choisie dans les paramètres du compte."""

    user_id = db.Column(db.String(36), db.ForeignKey("users.id"), primary_key=True)
    language = db.Column(db.String(8), nullable=False)


class ModerationReport(db.Model):
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    reporter_id = db.Column(db.String(36), db.ForeignKey("users.id"), nullable=False)
    target_id = db.Column(db.String(36), db.ForeignKey("users.id"), nullable=False, index=True)
    sheet_id = db.Column(db.String(36))
    reason = db.Column(db.String(1000), nullable=False)
    resolved = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())


class Notification(db.Model):
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    recipient_id = db.Column(db.String(36), db.ForeignKey("users.id"), nullable=False, index=True)
    sender_id = db.Column(db.String(36), db.ForeignKey("users.id"))
    kind = db.Column(db.String(20), nullable=False)
    body = db.Column(db.String(2000), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())


class SheetDownload(db.Model):
    sheet_id = db.Column(db.String(36), primary_key=True)
    total = db.Column(db.Integer, nullable=False)
