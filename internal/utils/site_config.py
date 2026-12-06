"""Configuration globale et surveillance du volume de données."""

import shutil
from collections import Counter

import click
from flask import current_app
from sqlalchemy import text
from sqlalchemy.dialects.sqlite import insert

from internal.database.model import Notification, Sheet, SheetDownload, SiteSetting, Star, User, db

DEFAULTS = {"theme": "papier", "language": "fr", "warning": 70, "critical": 90}


def setting(key, default=None):
    row = db.session.get(SiteSetting, key)
    return row.value if row else default


def set_setting(key, value):
    statement = insert(SiteSetting).values(key=key, value=value)
    db.session.execute(statement.on_conflict_do_update(
        index_elements=[SiteSetting.key], set_={"value": statement.excluded.value},
    ))


def preferences():
    return {**DEFAULTS, **setting("preferences", {})}


def usage_percent():
    usage = shutil.disk_usage(current_app.instance_path)
    return 100 * usage.used / usage.total if usage.total else 0


def check_storage():
    """Crée une notification par auteur et par épisode de saturation."""
    used = usage_percent()
    db.session.execute(text("BEGIN IMMEDIATE"))
    warning = preferences()["warning"]
    was_warned = setting("storage_warning", False)
    if used >= warning and not was_warned:
        authors = db.session.query(Sheet.owner_id).join(User, Sheet.owner_id == User.id).filter(
            User.is_ban.is_(False)
        ).distinct()
        db.session.add_all(Notification(
            recipient_id=author_id, kind="storage",
            body="Le disque du serveur se remplit. Supprime les fiches dont tu n’as plus besoin.",
        ) for (author_id,) in authors)
        set_setting("storage_warning", True)
    elif used < warning and was_warned:
        set_setting("storage_warning", False)
    db.session.commit()


def counted_download(sheet_id):
    statement = insert(SheetDownload).values(sheet_id=sheet_id, total=1)
    db.session.execute(statement.on_conflict_do_update(
        index_elements=[SheetDownload.sheet_id], set_={"total": SheetDownload.total + 1},
    ))


def cleanup_candidates():
    """Trie les fiches selon leurs étoiles, puis leurs téléchargements observés."""
    stars = dict(db.session.query(Star.file_id, db.func.count()).group_by(Star.file_id))
    downloads = dict(db.session.query(SheetDownload.sheet_id, SheetDownload.total))
    historical = Counter(
        sheet_id for (items,) in db.session.query(User.download_ids) for sheet_id in set(items or [])
    )
    rows = [(sheet, stars.get(sheet.id, 0), max(downloads.get(sheet.id, 0), historical[sheet.id]))
            for sheet in Sheet.query]
    return sorted(rows, key=lambda row: (row[1], row[2], row[0].id))


def register_config_commands(app):
    @app.cli.command("verifier-stockage")
    def verifier_stockage():
        check_storage()
        click.echo(f"{usage_percent():.1f}%")
