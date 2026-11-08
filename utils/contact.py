from werkzeug.utils import secure_filename
from pathlib import Path

def save_contact_file(priority, title, message):
    """
    Create a structured contact file with the given priority, title, and message.

    Args:
        priority (str): The priority level (1-5).
        title (str): The title of the contact message.
        message (str): The content of the contact message.

    Returns:
        str: The path to the created contact file.
    """

    title = title.replace(" ", "_").replace("/", "_").replace("\\", "_")
    
    # Ensure the priority is within the valid range
    if not (1 <= int(priority) <= 5):
        return {"error": "Priority must be between 1 and 5"}, 400

    # Create the directory structure based on priority
    directory = Path(f"contact_message/priority_{priority}")

    # Create a safe filename for the contact file
    safe_title = secure_filename(title)

    if len(title) == 0 or len(safe_title) == 0:
        return {"error": "Title cannot be empty or invalid"}, 400

    if len(safe_title) > 100:
        return {"error": "Title is too long (max 100 characters)"}, 400

    if safe_title != title:
        return {"error": "Title contains invalid characters"}, 400

    contact_path = f"contact_message/priority_{priority}/{safe_title}.txt"
    Path(contact_path).parent.mkdir(parents=True, exist_ok=True)
    with open(contact_path, "w", encoding="utf-8") as f:
        f.write("Title: " + title + "\n")
        f.write("Priority: " + str(priority) + "\n")
        f.write("Message: \n" + message + "\n")


def make_structure_contact():
    """
    Create the base directory structure for contact messages.

    This function ensures that the base directory for contact messages exists.
    """
    base_dir = Path("contact_message")
    base_dir.mkdir(parents=True, exist_ok=True)
    for priority in range(1, 6):
        (base_dir / f"priority_{priority}").mkdir(exist_ok=True)