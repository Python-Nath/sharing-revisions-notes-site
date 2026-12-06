"""Contrôles de chemins, de textes et de types de fichiers.

Toute donnée qui sert à construire un chemin passe par ici.
Le but est d'empêcher une fiche de sortir de matiere/ ou de uploads/.
"""

import re
import uuid
from pathlib import Path

from werkzeug.utils import secure_filename


# Seuls ces suffixes peuvent être publiés.
# Le HTML, le SVG et le JavaScript sont exclus : ouverts dans un navigateur,
# ils pourraient exécuter du code (faille XSS).
EXTENSIONS_AUTORISEES = {
    ".pdf",
    ".txt",
    ".md",
    ".csv",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".webp",
    ".doc",
    ".docx",
    ".ppt",
    ".pptx",
    ".xls",
    ".xlsx",
    ".odt",
    ".odp",
    ".ods",
    ".zip",
}

# Les dossiers du site n'utilisent que des lettres, des chiffres, « - » et « _ ».
# On refuse donc « .. », les barres obliques et les caractères de contrôle.
_SEGMENT = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,79}$")


def segment_ok(name):
    """Vrai si le nom peut être un dossier de matière, de classe ou de spécialité."""
    return isinstance(name, str) and _SEGMENT.fullmatch(name) is not None


def is_uuid(value):
    """Vrai uniquement pour un UUID version 4 écrit en minuscules, comme ceux que l'on crée."""
    if not isinstance(value, str):
        return False
    try:
        parsed = uuid.UUID(value)
    except (ValueError, AttributeError, TypeError):
        return False
    return parsed.version == 4 and str(parsed) == value


def clean_text(value, max_length):
    """Nettoie un titre ou une description. Retourne None si le texte est inutilisable."""
    if not isinstance(value, str):
        return None
    value = value.replace("\r\n", "\n").replace("\r", "\n").strip()
    if not value or len(value) > max_length or "\x00" in value:
        return None
    return value


def extension_allowed(filename):
    """Vrai si le suffixe du fichier est dans la liste autorisée."""
    if not isinstance(filename, str):
        return False
    return Path(filename).suffix.lower() in EXTENSIONS_AUTORISEES


def valid_stored_name(file_id, stored_name):
    """Le nom interne doit rester un simple fichier du dossier uploads, préfixé par l'id."""
    if not is_uuid(file_id) or not isinstance(stored_name, str):
        return False
    if stored_name != Path(stored_name).name:
        return False
    if "/" in stored_name or "\\" in stored_name or "\x00" in stored_name:
        return False
    # secure_filename retire les suites du type « ../ ». S'il modifie le nom, on le refuse.
    if secure_filename(stored_name) != stored_name:
        return False
    if not stored_name.startswith(file_id + "_"):
        return False
    return extension_allowed(stored_name)


def stored_name(file_id, original_filename):
    """Construit le nom unique « <uuid>_<nom sûr> », ou None si le type est interdit."""
    cleaned = secure_filename(original_filename or "")
    if not cleaned or not extension_allowed(cleaned):
        return None
    suffix = Path(cleaned).suffix.lower()
    if len(cleaned) > 100:
        cleaned = cleaned[: 100 - len(suffix)] + suffix
    name = f"{file_id}_{cleaned}"
    if not valid_stored_name(file_id, name):
        return None
    return name


def valid_category(subject, school_class, speciality):
    """Retourne la clé du cours si celui-ci est présent dans le catalogue."""
    from internal.database.model import Course, db

    category = (subject, school_class, speciality)
    if not all(segment_ok(part) for part in category):
        return None
    return category if db.session.get(Course, category) is not None else None
