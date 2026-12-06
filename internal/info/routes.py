"""Public catalog of courses and sheets."""

from flask import Blueprint, request

from internal.database.model import Sheet
from internal.utils.access import optional_user
from internal.utils.catalogue import categories, top_sheets
from internal.utils.etoiles import annotate_stars
from internal.utils.recherche import search_sheets
from internal.utils.security import valid_category

info_bp = Blueprint("info", __name__, url_prefix="/info")
CLASS_ORDER = {"2nd": 0, "1ere": 1, "term": 2}


@info_bp.get("/matiere")
def get_matiere():
    return {"matiere": sorted({row.subject for row in categories()}, key=str.lower)}


@info_bp.get("/classe/<matiere>")
def get_classe(matiere):
    classes = {row.school_class for row in categories(matiere)}
    if not classes:
        return {"error": "Matière introuvable"}, 404
    return {"classe": sorted(classes, key=lambda name: (CLASS_ORDER.get(name, 99), name))}


@info_bp.get("/specialite/<matiere>/<classe>")
def get_specialite(matiere, classe):
    options = {row.speciality for row in categories(matiere, classe)}
    if not options:
        return {"error": "Classe introuvable"}, 404
    return {"specialite": sorted(options, key=str.lower)}


@info_bp.get("/recherche")
def recherche():
    resultat, erreur = search_sheets(request.args, optional_user())
    if erreur:
        return {"error": erreur[0]}, erreur[1]
    return resultat, 200


@info_bp.get("/top-sheets")
def get_top_sheets():
    """Return the default home ranking with the current account's star state."""
    sheets = top_sheets()
    annotate_stars(sheets, optional_user())
    return {"metadata": sheets}


@info_bp.get("/files/<matiere>/<classe>/<specialite>")
def get_files(matiere, classe, specialite):
    if valid_category(matiere, classe, specialite) is None:
        return {"error": "Cours introuvable"}, 404
    sheets = Sheet.query.filter_by(subject=matiere, school_class=classe, speciality=specialite).order_by(Sheet.id)
    metadata = [dict(sheet.metadata_json) for sheet in sheets]
    annotate_stars(metadata, optional_user())
    return {"files": [item["id"] for item in metadata], "metadata": metadata}
