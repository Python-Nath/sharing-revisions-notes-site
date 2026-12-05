"""Signalements privés destinés au propriétaire et à ses développeurs."""

import io

from flask import Blueprint, Response, jsonify, render_template, request
from flask_jwt_extended import jwt_required
from PIL import Image, UnidentifiedImageError
from sqlalchemy.orm import defer

from database.model import Developer, IssueReport, db
from utils.access import require_user
from utils.http import error_response

contact_bp = Blueprint("contact", __name__, url_prefix="/contact")
MAX_IMAGE_SIZE = 5 * 1024 * 1024


@contact_bp.get("/contact-page")
@jwt_required()
def contact_page():
    return render_template("contact.html")


@contact_bp.post("/submit-contact")
@jwt_required()
def submit_contact():
    user, error = require_user()
    if error:
        return error
    request.max_content_length = MAX_IMAGE_SIZE + 64 * 1024
    priority = request.form.get("priority", type=int)
    title = request.form.get("title", "").strip()
    message = request.form.get("message", "").strip()
    if priority not in range(1, 6) or not (0 < len(title) <= 100 and 0 < len(message) <= 4000):
        return jsonify(error="Renseigne le titre, le message et une priorité de 1 à 5."), 400

    report = IssueReport(author_id=user.id, title=title, message=message, priority=priority)
    image = request.files.get("image")
    if image and image.filename:
        raw = image.stream.read(MAX_IMAGE_SIZE + 1)
        if len(raw) > MAX_IMAGE_SIZE:
            return jsonify(error="La capture dépasse 5 Mo."), 413
        try:
            with Image.open(io.BytesIO(raw), formats=("PNG", "JPEG", "WEBP")) as capture:
                if capture.width * capture.height > 16_000_000:
                    return jsonify(error="La capture dépasse 16 millions de pixels."), 400
                capture.verify()
        except (UnidentifiedImageError, OSError, SyntaxError, ValueError, Image.DecompressionBombError):
            return jsonify(error="Choisis une image PNG, JPEG ou WebP valide."), 400
        report.image = raw
        report.image_type = Image.MIME[capture.format]

    db.session.add(report)
    db.session.commit()
    return jsonify(message="Signalement transmis aux développeurs."), 201


def _developer_only():
    user, error = require_user()
    if error:
        return error
    if user.role != "owner" and db.session.get(Developer, user.id) is None:
        return error_response("Espace réservé aux développeurs", 403)
    return None


@contact_bp.get("/signalements")
@jwt_required()
def reports_page():
    error = _developer_only()
    if error:
        return error
    reports = IssueReport.query.options(defer(IssueReport.image)).order_by(
        IssueReport.priority.desc(), IssueReport.created_at.desc()
    ).paginate(per_page=25)
    return render_template("signalements.html", reports=reports)


@contact_bp.get("/signalements/<report_id>/image")
@jwt_required()
def report_image(report_id):
    error = _developer_only()
    if error:
        return error
    report = db.session.get(IssueReport, report_id)
    if report is None or report.image is None:
        return error_response("Image introuvable", 404)
    return Response(report.image, mimetype=report.image_type)
