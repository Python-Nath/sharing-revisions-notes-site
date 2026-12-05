"""Propositions et approbations de déploiement dans l’espace développeur."""

import re

import click
from flask import Blueprint, jsonify, render_template, request, url_for
from flask_jwt_extended import jwt_required
from sqlalchemy.exc import IntegrityError

from database.model import CodeApproval, CodeProposal, Developer, db
from utils.access import require_user
from utils.code_reviews import review_status
from utils.http import error_response

code_bp = Blueprint("code", __name__, url_prefix="/developpement")


@code_bp.route("/revisions", methods=["GET", "POST"])
@jwt_required()
def revisions():
    user, error = require_user()
    if error:
        return error
    developer = db.session.get(Developer, user.id)
    if developer is None and (user.role != "owner" or request.method != "GET"):
        return error_response("Espace réservé aux développeurs", 403)

    if request.method == "GET":
        proposals = CodeProposal.query.order_by(CodeProposal.created_at.desc()).paginate(per_page=25)
        statuses = {proposal.revision: review_status(proposal) for proposal in proposals.items}
        return render_template("revisions.html", proposals=proposals, statuses=statuses, user=user, developer=developer)

    revision = request.form.get("revision", "").strip().lower()
    if not re.fullmatch(r"[a-f0-9]{40}", revision):
        return jsonify(error="Indique le SHA Git complet du commit."), 400
    action = request.form.get("action")
    if action == "proposer":
        summary = request.form.get("summary", "").strip()
        if not 0 < len(summary) <= 300:
            return jsonify(error="Indique une description de 1 à 300 caractères."), 400
        db.session.add(CodeProposal(revision=revision, author_id=user.id, summary=summary))
    elif action == "approuver":
        proposal = db.session.get(CodeProposal, revision)
        if proposal is None:
            return jsonify(error="Révision introuvable."), 404
        if proposal.author_id == user.id:
            return jsonify(error="Une autre personne doit valider cette révision."), 403
        db.session.add(CodeApproval(revision=revision, reviewer_id=user.id))
    else:
        return jsonify(error="Action non reconnue."), 400

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(error="Cette proposition ou approbation existe déjà."), 409
    return jsonify(redirect=url_for("code.revisions"))


def register_review_command(app):
    @app.cli.command("verifier-revision")
    @click.argument("revision")
    def verify_revision(revision):
        """Bloque un déploiement si la révision n'a pas assez d'approbations."""
        proposal = db.session.get(CodeProposal, revision)
        if proposal is None or not review_status(proposal)["approved"]:
            raise click.ClickException("Cette révision n’a pas les approbations requises.")
        click.echo("Révision approuvée.")
