"""Publication, modification et téléchargement des fiches en SQLite."""

import uuid

from flask import current_app, jsonify
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.utils import secure_filename

from internal.database.model import Comment, Sheet, Star, User, db
from internal.utils.access import peut_gerer_fiche
from internal.utils.http import error_response
from internal.utils.security import clean_text, is_uuid, stored_name, valid_category


def location_cache(metadata):
    return {key: metadata[key] for key in ("id", "filename", "matiere", "classe", "specialite")}


def public_metadata(metadata):
    return {
        key: metadata.get(key) or ""
        for key in ("id", "title", "author", "desc", "original_filename", "matiere", "classe", "specialite")
    }


def _sheet(file_id):
    return db.session.get(Sheet, file_id) if is_uuid(file_id) else None


def read_metadata(file_id):
    sheet = _sheet(file_id)
    return sheet.metadata_json if sheet else None


def files_from_cache(file_ids):
    ids = list(dict.fromkeys(item for item in (file_ids or []) if is_uuid(item)))
    sheets = {sheet.id: sheet for sheet in Sheet.query.filter(Sheet.id.in_(ids))}
    return [public_metadata(sheets[item].metadata_json) for item in ids if item in sheets]


def owner_of(file_id):
    if not is_uuid(file_id):
        return None, error_response("Identifiant de fiche invalide", 400)
    sheet = _sheet(file_id)
    if sheet is None:
        return None, error_response("Fiche introuvable", 404)
    owner = db.session.get(User, sheet.owner_id) if sheet.owner_id else None
    if owner is None:
        return None, error_response("Propriétaire introuvable", 404)
    return owner, None


def _metadata(file_id, user, category, title, description, filename, original):
    subject, school_class, speciality = category
    return {
        "id": file_id, "author": user.username, "title": title, "desc": description,
        "filename": filename, "original_filename": original, "matiere": subject,
        "classe": school_class, "specialite": speciality,
    }


def _commit():
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Échec d’écriture d’une fiche")
        return jsonify(error="Enregistrement impossible"), 500
    return None


def store_upload(user, subject, school_class, speciality, storage, title, description):
    category = valid_category(subject, school_class, speciality)
    if category is None:
        return jsonify(error="Catégorie introuvable"), 404
    title, description = clean_text(title, 120), clean_text(description, 2000)
    if not title or not description:
        return jsonify(error="Le titre et la description sont obligatoires (120 et 2000 caractères maximum)."), 400
    if storage is None or not storage.filename:
        return jsonify(error="Aucun fichier sélectionné"), 400
    file_id = str(uuid.uuid4())
    filename = stored_name(file_id, storage.filename)
    if not filename:
        return jsonify(error="Type de fichier non autorisé."), 400
    body = storage.read()
    if not body:
        return jsonify(error="Le fichier est vide"), 400
    metadata = _metadata(file_id, user, category, title, description, filename, secure_filename(storage.filename))
    db.session.add(Sheet(
        id=file_id, owner_id=user.id, subject=subject, school_class=school_class, speciality=speciality,
        metadata_json=metadata, size=len(body), body=body,
    ))
    user.uploaded_files = [*(user.uploaded_files or []), file_id]
    user.uploaded_metadatas = {**(user.uploaded_metadatas or {}), file_id: location_cache(metadata)}
    return _commit() or (jsonify(message="Fiche publiée", metadata=metadata), 201)


def update_file(owner, file_id, form, storage, acteur=None):
    if not peut_gerer_fiche(acteur, owner):
        return jsonify(error="Accès refusé"), 403
    sheet = _sheet(file_id)
    if sheet is None or sheet.owner_id != owner.id:
        return jsonify(error="Fiche introuvable"), 404
    category = valid_category(form.get("matiere"), form.get("classe"), form.get("specialite"))
    if category is None:
        return jsonify(error="Catégorie introuvable"), 404
    title, description = clean_text(form.get("title"), 120), clean_text(form.get("desc"), 2000)
    if not title or not description:
        return jsonify(error="Le titre et la description sont obligatoires."), 400
    filename = sheet.metadata_json["filename"]
    original = sheet.metadata_json["original_filename"]
    if storage is not None and storage.filename:
        filename = stored_name(file_id, storage.filename)
        if not filename:
            return jsonify(error="Type de fichier non autorisé."), 400
        body = storage.read()
        if not body:
            return jsonify(error="Le fichier est vide"), 400
        sheet.body, sheet.size = body, len(body)
        original = secure_filename(storage.filename)

    sheet.subject, sheet.school_class, sheet.speciality = category
    sheet.metadata_json = _metadata(file_id, owner, category, title, description, filename, original)
    cache = location_cache(sheet.metadata_json)
    owner.uploaded_metadatas = {**(owner.uploaded_metadatas or {}), file_id: cache}
    for person in User.query.all():
        downloads = person.download_metadatas or {}
        if file_id in downloads:
            person.download_metadatas = {**downloads, file_id: cache}
    Comment.query.filter(
        Comment.file_id == file_id, Comment.handler_id == acteur.id, Comment.status.in_(("pris", "valide")),
    ).update({Comment.corrected: True}, synchronize_session=False)
    return _commit() or (jsonify(message="Fiche mise à jour"), 200)


def remove_file(acteur, file_id):
    owner, error = owner_of(file_id)
    if error:
        return error
    if not peut_gerer_fiche(acteur, owner):
        return jsonify(error="Accès refusé"), 403
    Star.query.filter_by(file_id=file_id).delete()
    Comment.query.filter_by(file_id=file_id).delete()
    owner.uploaded_files = [item for item in (owner.uploaded_files or []) if item != file_id]
    owner.uploaded_metadatas = {key: value for key, value in (owner.uploaded_metadatas or {}).items() if key != file_id}
    db.session.delete(_sheet(file_id))
    return _commit() or (jsonify(message="Fiche supprimée"), 200)


def resolve_download(subject, school_class, speciality, file_id):
    if not is_uuid(file_id):
        return None, (jsonify(error="Identifiant de fiche invalide"), 400)
    sheet = _sheet(file_id)
    if sheet is None or (sheet.subject, sheet.school_class, sheet.speciality) != (subject, school_class, speciality):
        return None, (jsonify(error="Fiche introuvable"), 404)
    original = secure_filename(sheet.metadata_json["original_filename"]) or "fiche"
    return (sheet.body, original, location_cache(sheet.metadata_json)), None


def remember_download(user, file_id, cache):
    if user is None or user.is_ban:
        return
    if file_id not in (user.download_ids or []):
        user.download_ids = [*(user.download_ids or []), file_id]
    user.download_metadatas = {**(user.download_metadatas or {}), file_id: cache}
    db.session.commit()
