"""Shared HTTP helpers. HTML navigation and JSON API callers receive errors in their requested format."""

from urllib.parse import quote

from flask import jsonify, redirect, render_template, request


def wants_html():
    """Identify HTML navigation rather than an API request."""
    if request.method != "GET":
        return False
    # These prefixes return data even when opened directly in the browser.
    if request.path.startswith(("/info", "/upload", "/download")):
        return False
    accept = request.headers.get("Accept", "")
    return "text/html" in accept


def error_response(message, status):
    """Return a readable HTML or JSON error response."""
    if wants_html():
        return render_template("erreur.html", message=message), status
    return jsonify({"error": message}), status


def safe_next_url(value, default="/accueil"):
    """Accept only an internal path and prevent external redirects."""
    if not isinstance(value, str):
        return default
    if not value.startswith("/") or value.startswith("//"):
        return default
    if "\\" in value or any(ord(char) <= 32 or ord(char) == 127 for char in value):
        return default
    return value


def redirect_to_login():
    """Redirect to login and remember the requested page."""
    target = safe_next_url(request.path, "/accueil")
    return redirect("/auth/login-page?next=" + quote(target, safe="/"))
