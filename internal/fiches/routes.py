"""Routes for sheet stars and comments. Session authentication and CSRF protect writes."""

from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from internal.utils.access import require_user
from internal.utils.commentaires import lister, prendre, publier, retirer, valider
from internal.utils.etoiles import basculer
from internal.utils.security import is_uuid


fiches_bp = Blueprint("fiches", __name__, url_prefix="/fiches")


def _connecte():
    return require_user()


def _id_invalide(file_id):
    if is_uuid(file_id):
        return None
    return jsonify({"error": "Identifiant de fiche invalide"}), 400


def _reponse(resultat, erreur, code=200):
    if erreur:
        return jsonify({"error": erreur[0]}), erreur[1]
    return jsonify(resultat), code


@fiches_bp.route("/<file_id>/etoile", methods=["POST"])
@jwt_required()
def etoile(file_id):
    """Add a star for this account or remove its existing star."""
    user, error = _connecte()
    if error:
        return error
    invalide = _id_invalide(file_id)
    if invalide:
        return invalide
    return _reponse(*basculer(user, file_id))


@fiches_bp.route("/<file_id>/commentaires", methods=["GET"])
@jwt_required()
def commentaires(file_id):
    """List comments on this sheet that the account is permitted to read."""
    user, error = _connecte()
    if error:
        return error
    invalide = _id_invalide(file_id)
    if invalide:
        return invalide
    return _reponse(*lister(user, file_id))


@fiches_bp.route("/<file_id>/commentaires", methods=["POST"])
@jwt_required()
def ajouter_commentaire(file_id):
    """Create a comment from its text and audience."""
    user, error = _connecte()
    if error:
        return error
    invalide = _id_invalide(file_id)
    if invalide:
        return invalide
    if request.content_length is not None and request.content_length > 16_000:
        return jsonify({"error": "Commentaire trop volumineux"}), 413
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Un objet JSON est requis"}), 400
    resultat, erreur = publier(user, file_id, data.get("texte"), data.get("audience"))
    return _reponse(resultat, erreur, 201)


@fiches_bp.route("/<file_id>/commentaires/<comment_id>/prendre", methods=["POST"])
@jwt_required()
def prendre_commentaire(file_id, comment_id):
    """Assign the comment to the first authorized caller that claims it."""
    user, error = _connecte()
    if error:
        return error
    invalide = _id_invalide(file_id)
    if invalide:
        return invalide
    return _reponse(*prendre(user, file_id, comment_id))


@fiches_bp.route("/<file_id>/commentaires/<comment_id>/valider", methods=["POST"])
@jwt_required()
def valider_commentaire(file_id, comment_id):
    """Mark a comment resolved if the caller is allowed to validate it."""
    user, error = _connecte()
    if error:
        return error
    invalide = _id_invalide(file_id)
    if invalide:
        return invalide
    return _reponse(*valider(user, file_id, comment_id))


@fiches_bp.route("/<file_id>/commentaires/<comment_id>", methods=["DELETE"])
@jwt_required()
def retirer_commentaire(file_id, comment_id):
    """Remove a claimed comment after its handler updates the sheet."""
    user, error = _connecte()
    if error:
        return error
    invalide = _id_invalide(file_id)
    if invalide:
        return invalide
    return _reponse(*retirer(user, file_id, comment_id))
