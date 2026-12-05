"""Copie la base historique dans un volume vide avec l’API de sauvegarde SQLite."""

import sqlite3
import sys
from contextlib import closing
from pathlib import Path


def restore(source, target):
    if not source.is_file():
        raise ValueError(f"Base source introuvable : {source}")
    with target.open("xb"):
        pass
    try:
        with closing(sqlite3.connect(source.resolve().as_uri() + "?mode=ro", uri=True)) as old_db:
            with closing(sqlite3.connect(target)) as new_db:
                old_db.backup(new_db)
                check = list(new_db.execute("PRAGMA quick_check"))
                if check != [("ok",)]:
                    raise ValueError(f"Sauvegarde SQLite invalide : {check}")
    except (OSError, sqlite3.Error, ValueError):
        target.unlink()
        raise


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage : python database/restore_legacy.py SOURCE DESTINATION")
    try:
        restore(Path(sys.argv[1]), Path(sys.argv[2]))
    except (OSError, sqlite3.Error, ValueError) as error:
        raise SystemExit(str(error)) from error
    print("Base historique restaurée.")
