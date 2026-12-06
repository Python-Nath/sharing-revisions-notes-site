"""Persist a redeployment request for the service running on the host."""

from uuid import uuid4

import click
from sqlalchemy.dialects.sqlite import insert

from internal.database.model import SiteSetting, db

KEY = "demande_mise_a_jour"


def demander_mise_a_jour():
    statement = insert(SiteSetting).values(key=KEY, value=uuid4().hex)
    db.session.execute(statement.on_conflict_do_update(
        index_elements=[SiteSetting.key], set_={"value": statement.excluded.value},
    ))
    db.session.commit()


def register_update_commands(app):
    @app.cli.command("demande-mise-a-jour")
    def lire_demande():
        demande = db.session.get(SiteSetting, KEY)
        if demande is not None:
            click.echo(demande.value)

    @app.cli.command("terminer-mise-a-jour")
    @click.argument("identifiant")
    def terminer_demande(identifiant):
        # Preserve any newer update request submitted while the build was running.
        db.session.execute(db.delete(SiteSetting).where(
            SiteSetting.key == KEY, db.func.json_extract(SiteSetting.value, "$") == identifiant,
        ))
        db.session.commit()
