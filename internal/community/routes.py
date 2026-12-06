"""Community reports, moderation, and private messages."""

from flask import Blueprint, jsonify, render_template, request, url_for
from flask_jwt_extended import jwt_required

from internal.database.model import ModerationReport, Notification, Sheet, User, db
from internal.utils.access import can_moderate, require_roles, require_user, set_ban
from internal.utils.http import error_response
from internal.utils.security import clean_text

community_bp = Blueprint("community", __name__, url_prefix="/communaute")
STAFF = ("moderator", "admin", "owner")


@community_bp.get("/messages")
@jwt_required()
def inbox():
    user, error = require_user()
    if error:
        return error
    messages = Notification.query.filter_by(recipient_id=user.id).order_by(
        Notification.created_at.desc(), Notification.id.desc()
    ).paginate(per_page=25)
    return render_template("notifications.html", messages=messages)


@community_bp.route("/signaler", methods=["GET", "POST"])
@jwt_required()
def report():
    user, error = require_user()
    if error:
        return error
    sheet_id = request.values.get("sheet_id")
    sheet = db.session.get(Sheet, sheet_id) if sheet_id else None
    if sheet_id and sheet is None:
        return error_response("Fiche introuvable", 404)
    if request.method == "GET":
        return render_template("report_account.html", sheet=sheet)
    target = db.session.get(User, sheet.owner_id) if sheet and sheet.owner_id else None
    if sheet is None:
        target = User.query.filter_by(username=request.form.get("username", "").strip()).first()
    if target is None:
        return jsonify(error="Compte introuvable"), 404
    reason = clean_text(request.form.get("reason"), 1000)
    if not reason or target.id == user.id:
        return jsonify(error="Indique un motif valide pour signaler un autre compte."), 400
    db.session.add(ModerationReport(
        reporter_id=user.id, target_id=target.id, sheet_id=sheet_id or None, reason=reason,
    ))
    db.session.commit()
    return jsonify(message="Signalement enregistré."), 201


@community_bp.route("/moderation", methods=["GET", "POST"])
@jwt_required()
def moderation():
    actor, error = require_user()
    if error:
        return error
    error = require_roles(actor, STAFF)
    if error:
        return error
    if request.method == "GET":
        reports = ModerationReport.query.filter_by(resolved=False).join(
            User, User.id == ModerationReport.target_id
        ).with_entities(ModerationReport, User)
        if actor.role == "moderator":
            reports = reports.filter(User.role == "user")
        elif actor.role == "admin":
            reports = reports.filter(User.role.in_(("user", "moderator")))
        return render_template("community_moderation.html", reports=reports.order_by(
            ModerationReport.created_at.desc()
        ).paginate(per_page=25))

    report_id = request.form.get("report_id")
    report = db.session.get(ModerationReport, report_id) if report_id else None
    if report_id and (report is None or report.resolved):
        return jsonify(error="Signalement introuvable."), 404
    target = (db.session.get(User, report.target_id) if report else
              User.query.filter_by(username=request.form.get("username", "").strip()).first())
    if target is None:
        return jsonify(error="Compte introuvable"), 404
    action = request.form.get("command", "message")
    if report and actor.role != "owner" and not can_moderate(actor, target):
        return jsonify(error="Accès refusé"), 403
    if action == "block" and report:
        if not can_moderate(actor, target):
            return jsonify(error="Accès refusé"), 403
        report.resolved = True
        return set_ban(actor, target.id, True)
    if action == "resolve" and report:
        report.resolved = True
    elif action == "message":
        body = clean_text(request.form.get("body"), 2000)
        if body is None:
            return jsonify(error="Renseigne un message de 1 à 2000 caractères."), 400
        db.session.add(Notification(
            recipient_id=target.id, sender_id=actor.id, kind="moderation" if report else "message", body=body,
        ))
        if report:
            report.resolved = True
    else:
        return jsonify(error="Action non reconnue."), 400
    db.session.commit()
    return jsonify(redirect=url_for("community.moderation"))
