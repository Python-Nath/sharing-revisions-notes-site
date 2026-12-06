"""Theme palettes and account appearance preferences."""

from internal.database.model import Appearance, db

THEMES = {
    "papier": ("Papier", "Fond crème et accents verts"),
    "azur": ("Azur", "Fond clair et accents bleus"),
    "nuit": ("Nuit", "Fond sombre et accents turquoise"),
}


def account_theme(user):
    preference = db.session.get(Appearance, user.id) if user is not None else None
    return preference.theme if preference is not None and preference.theme in THEMES else None
