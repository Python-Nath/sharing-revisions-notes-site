"""Sheet stars. The public count hides individual voters and only exposes the signed-in user’s own vote."""

from datetime import datetime, timezone

from sqlalchemy.exc import IntegrityError

from internal.database.model import Star, db
from internal.utils.catalogue import all_sheet_metadata, find_sheet, public_sheet_view
from internal.utils.security import is_uuid


def _maintenant():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def compter(file_ids):
    """Return star counts by sheet ID, using zero for unknown IDs."""
    identifiants = [file_id for file_id in file_ids if is_uuid(file_id)]
    if not identifiants:
        return {}
    rows = (
        db.session.query(Star.file_id, db.func.count(Star.id))
        .filter(Star.file_id.in_(identifiants))
        .group_by(Star.file_id)
        .all()
    )
    return {file_id: nombre for file_id, nombre in rows}


def deja_etoilees(user_id, file_ids):
    """Return the requested IDs that this account has starred."""
    identifiants = [file_id for file_id in file_ids if is_uuid(file_id)]
    if not user_id or not identifiants:
        return set()
    rows = (
        Star.query.filter(Star.user_id == user_id, Star.file_id.in_(identifiants))
        .with_entities(Star.file_id)
        .all()
    )
    return {file_id for (file_id,) in rows}


def annotate_stars(fiches, user):
    """Add public star counts and the current account’s selection."""
    identifiants = [fiche.get("id") for fiche in fiches if is_uuid(fiche.get("id"))]
    comptes = compter(identifiants)
    miennes = deja_etoilees(user.id, identifiants) if user is not None else set()
    for fiche in fiches:
        identifiant = fiche.get("id")
        fiche["etoiles"] = int(comptes.get(identifiant, 0))
        fiche["etoile_moi"] = identifiant in miennes
    return fiches


def nombre_pour(file_id):
    return int(compter([file_id]).get(file_id, 0))


def basculer(user, file_id):
    """Toggle the account’s star and return response data or an error."""
    if find_sheet(file_id) is None:
        return None, ("Fiche introuvable", 404)

    existante = Star.query.filter_by(user_id=user.id, file_id=file_id).first()
    if existante is not None:
        db.session.delete(existante)
        db.session.commit()
        return {"etoile": False, "etoiles": nombre_pour(file_id)}, None

    db.session.add(Star(user_id=user.id, file_id=file_id, created_at=_maintenant()))
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return {"etoile": True, "etoiles": nombre_pour(file_id)}, None
    return {"etoile": True, "etoiles": nombre_pour(file_id)}, None


def _courte(meta, etoiles):
    vue = public_sheet_view(meta)
    return {
        "id": vue["id"],
        "titre": vue["title"] or "Sans titre",
        "auteur": vue["author"],
        "matiere": vue["matiere"],
        "classe": vue["classe"],
        "specialite": vue["specialite"],
        "etoiles": etoiles,
    }


def classement():
    """Return the overall winner and each subject’s highest-rated sheets. Ties within a subject are preserved. The overall result is ordered by title and ID."""
    fiches = all_sheet_metadata()
    comptes = compter([fiche["id"] for fiche in fiches])
    total = sum(comptes.values())
    par_matiere = {}
    for meta in fiches:
        etoiles = int(comptes.get(meta["id"], 0))
        if etoiles <= 0:
            continue
        par_matiere.setdefault(meta.get("matiere") or "", []).append((meta, etoiles))

    groupes = []
    gagnantes = []
    for matiere in sorted(par_matiere):
        lignes = par_matiere[matiere]
        meilleur = max(etoiles for _meta, etoiles in lignes)
        tete = [
            _courte(meta, etoiles)
            for meta, etoiles in lignes
            if etoiles == meilleur
        ]
        tete.sort(key=lambda fiche: ((fiche["titre"] or "").casefold(), fiche["id"]))
        groupes.append({"matiere": matiere, "fiches": tete})
        gagnantes.extend(tete)

    gagnantes.sort(key=lambda fiche: (-fiche["etoiles"], (fiche["titre"] or "").casefold(), fiche["id"]))
    return {
        "total": total,
        "plus_etoilee": gagnantes[0] if gagnantes else None,
        "par_matiere": groupes,
    }
