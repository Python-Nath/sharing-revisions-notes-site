"""Catalogue des cours et des fiches dans SQLite."""

from internal.database.model import Course, Sheet, db
from internal.utils.files import public_metadata, read_metadata


def categories(subject=None, school_class=None):
    query = Course.query
    if subject is not None:
        query = query.filter_by(subject=subject)
    if school_class is not None:
        query = query.filter_by(school_class=school_class)
    return query


def toutes_les_fiches():
    return [sheet.metadata_json for sheet in Sheet.query]


def trouver_fiche(file_id):
    return read_metadata(file_id)


def vue_publique(meta):
    return public_metadata(meta)


def taille_octets(meta):
    return db.session.query(Sheet.size).filter_by(id=meta["id"]).scalar() or 0
