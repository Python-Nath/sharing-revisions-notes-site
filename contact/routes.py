from flask import Blueprint, render_template, request

from utils.contact import save_contact_file, make_structure_contact

contact_bp = Blueprint('contact', __name__, url_prefix="/contact", template_folder='templates')
make_structure_contact()  # Ensure the directory structure exists when the blueprint is initialized

@contact_bp.route("/contact-page", methods=["GET"])
def contact_page():
    """Render the contact page."""
    return render_template("contact.html")

@contact_bp.route("/submit-contact", methods=["POST"])
def submit_contact():
    """Handle the submission of the contact form."""
    priority = request.form.get("priority")
    title = request.form.get("title")
    message = request.form.get("message")

    if not priority or not title or not message:
        return {"error": "All fields are required"}, 400

    result = save_contact_file(priority, title, message)
    if isinstance(result, tuple) and len(result) == 2 and isinstance(result[1], int):
        return result  # Return error response if save_contact_file returned an error

    return {"message": "Contact form submitted successfully"}, 200