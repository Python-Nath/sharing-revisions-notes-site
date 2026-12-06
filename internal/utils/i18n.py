"""Local interface translations. Published content retains its original language."""

import json
from pathlib import Path

from flask import request

from internal.database.model import LanguagePreference, db
from internal.utils.access import optional_user
from internal.utils.site_config import preferences

LANGUAGES = {"fr": "Français", "en": "English", "es": "Español", "de": "Deutsch", "it": "Italiano"}

with Path(__file__).with_name("translations.json").open(encoding="utf-8") as file:
    CATALOGS = json.load(file)


def account_language(user):
    preference = db.session.get(LanguagePreference, user.id) if user is not None else None
    language = preference.language if preference else (request.cookies.get("fiches_langue") if user is None else None)
    return language if language in LANGUAGES else preferences()["language"]


def translate(message, language=None):
    if not isinstance(message, str):
        return message
    if language is None:
        language = account_language(optional_user())
    return CATALOGS.get(language, {}).get(message, message)


def template_language(user):
    language = account_language(user)
    catalog = CATALOGS.get(language, {})
    return {"langue_active": language, "traductions": catalog, "tr": catalog_message(catalog)}


def catalog_message(catalog):
    def message(source):
        return catalog.get(source, source)
    return message
