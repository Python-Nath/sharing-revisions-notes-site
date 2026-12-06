"""SQLite models for accounts, sessions, sheets, course categories, reports, and settings."""

import uuid

from flask_sqlalchemy import SQLAlchemy


db = SQLAlchemy()


def generate_uuid():
    """Generate a unique account identifier separate from sheet identifiers."""
    return str(uuid.uuid4())


class User(db.Model):
    """An account with the student, moderator, administrator, or owner role."""

    __tablename__ = "users"

    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    name = db.Column(db.String(100), nullable=False)
    surname = db.Column(db.String(100), nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=False)
    # Store only the Werkzeug password hash.
    password = db.Column(db.String(200), nullable=False)
    # Read the role on each request. A unique index allows at most one owner.
    role = db.Column(db.String(20), nullable=False, default="user")
    is_ban = db.Column(db.Boolean, nullable=False, default=False)
    # Require an initial password change for newly provisioned accounts.
    must_change_password = db.Column(db.Boolean, nullable=False, default=True)
    # SQLAlchemy creates new list and dict defaults for each row.
    download_ids = db.Column(db.JSON, nullable=True, default=list)
    download_metadatas = db.Column(db.JSON, nullable=True, default=dict)
    uploaded_files = db.Column(db.JSON, nullable=True, default=list)
    uploaded_metadatas = db.Column(db.JSON, nullable=True, default=dict)
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    updated_at = db.Column(db.DateTime, server_default=db.func.now(), onupdate=db.func.now())

    def __repr__(self):
        return f"<User {self.username}>"


class LoginFailure(db.Model):
    """An authentication failure shared by all workers through SQLite."""

    __tablename__ = "login_failures"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), nullable=False, index=True)
    occurred_at = db.Column(db.Float, nullable=False, index=True)


class Presence(db.Model):
    """A session tracked using the JWT ID, from sign-in until expiration or logout."""

    __tablename__ = "presences"

    jti = db.Column(db.String(36), primary_key=True)
    user_id = db.Column(db.String(36), nullable=False, index=True)
    created_at = db.Column(db.DateTime, nullable=False)
    last_seen = db.Column(db.DateTime, nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False, index=True)
    user_agent = db.Column(db.String(240), nullable=False, default="")
    revoked = db.Column(db.Boolean, nullable=False, default=False)


class Star(db.Model):
    """One star per account and sheet."""

    __tablename__ = "stars"
    __table_args__ = (
        db.UniqueConstraint("user_id", "file_id", name="uq_etoile_compte_fiche"),
    )

    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    user_id = db.Column(db.String(36), nullable=False, index=True)
    file_id = db.Column(db.String(36), nullable=False, index=True)
    created_at = db.Column(db.DateTime, nullable=False)


class Comment(db.Model):
    """Feedback on a sheet with a defined audience and a single handler. Existing audience and status keys are part of the stored data contract."""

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
    # Track whether the handler edited the sheet after claiming the comment.
    corrected = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False)
    updated_at = db.Column(db.DateTime, nullable=False)


class IssueReport(db.Model):
    """A private technical report with an optional image."""

    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    author_id = db.Column(db.String(36), nullable=False)
    title = db.Column(db.String(100), nullable=False)
    message = db.Column(db.String(4000), nullable=False)
    priority = db.Column(db.Integer, db.CheckConstraint("priority BETWEEN 1 AND 5"), nullable=False)
    image = db.Column(db.LargeBinary)
    image_type = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())


class Course(db.Model):
    """A course category that can exist without any sheets."""

    subject = db.Column(db.String(100), primary_key=True)
    school_class = db.Column(db.String(100), primary_key=True)
    speciality = db.Column(db.String(100), primary_key=True)


class Sheet(db.Model):
    """A sheet and its document stored in the same SQLite transaction."""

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
    """The account’s theme preference shared across its devices."""

    user_id = db.Column(db.String(36), db.ForeignKey("users.id"), primary_key=True)
    theme = db.Column(db.String(16), nullable=False)


class LanguagePreference(db.Model):
    """The language selected in the account’s interface settings."""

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
