"""Public legal, privacy, cookie, and license pages. These views do not query the database."""

from flask import Blueprint, render_template


legal_bp = Blueprint("legal", __name__, url_prefix="/legal")


@legal_bp.route("/mentions", methods=["GET"])
def mentions():
    """Describe who publishes the site and what it does."""
    return render_template("legal/mentions.html")


@legal_bp.route("/confidentialite", methods=["GET"])
def confidentialite():
    """Describe what data is kept, why, and for how long."""
    return render_template("legal/confidentialite.html")


@legal_bp.route("/cookies", methods=["GET"])
def cookies():
    """List cookies and explain how to reset the acknowledgement."""
    return render_template("legal/cookies.html")


@legal_bp.route("/licences", methods=["GET"])
def licences():
    """Show the licenses of libraries used by the server."""
    return render_template("legal/licences.html")
