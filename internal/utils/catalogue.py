"""SQLite-backed course and sheet catalog."""

from internal.database.model import Course, Sheet, Star, db
from internal.utils.files import public_metadata, read_metadata


def categories(subject=None, school_class=None):
    query = Course.query
    if subject is not None:
        query = query.filter_by(subject=subject)
    if school_class is not None:
        query = query.filter_by(school_class=school_class)
    return query


def all_sheet_metadata():
    return [sheet.metadata_json for sheet in Sheet.query]


def top_sheets(limit=12):
    """Return public sheet metadata ranked by stars without loading documents."""
    counts = (
        db.select(Star.file_id, db.func.count().label("stars"))
        .group_by(Star.file_id)
        .subquery()
    )
    statement = (
        db.select(Sheet.metadata_json)
        .outerjoin(counts, counts.c.file_id == Sheet.id)
        .order_by(
            db.func.coalesce(counts.c.stars, 0).desc(),
            db.func.lower(db.func.json_extract(Sheet.metadata_json, "$.title")),
            Sheet.id,
        )
        .limit(limit)
    )
    return [public_metadata(metadata) for metadata in db.session.scalars(statement)]


def find_sheet(file_id):
    return read_metadata(file_id)


def public_sheet_view(meta):
    return public_metadata(meta)


def sheet_size_bytes(meta):
    return db.session.query(Sheet.size).filter_by(id=meta["id"]).scalar() or 0
