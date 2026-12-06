#!/bin/sh
set -eu

case "${1:-}" in
    pyinstaller)
        python -m PyInstaller --noconfirm --clean --onefile --paths . \
          --name fiches-pyinstaller-linux-x86_64 \
          --add-data 'templates:templates' --add-data 'static:static' \
          --add-data 'internal/auth:internal/auth' \
          --add-data 'internal/database/courses.json:internal/database' \
          --add-data 'internal/utils/translations.json:internal/utils' \
          --hidden-import sqlalchemy.dialects.sqlite.pysqlite packaging/launcher.py
        ;;
    nuitka)
        PYTHONPATH="$PWD" python -m nuitka --onefile --assume-yes-for-downloads --output-dir=dist \
          --output-filename=fiches-nuitka-linux-x86_64 \
          --include-data-dir=templates=templates --include-data-dir=static=static \
          --include-data-dir=internal/auth=internal/auth \
          --include-data-files=internal/database/courses.json=internal/database/courses.json \
          --include-data-files=internal/utils/translations.json=internal/utils/translations.json \
          --include-module=sqlalchemy.dialects.sqlite.pysqlite --include-module=PIL.PngImagePlugin \
          --include-module=PIL.JpegImagePlugin --include-module=PIL.WebPImagePlugin packaging/launcher.py
        ;;
    *) echo "Usage : sh packaging/build.sh pyinstaller|nuitka" >&2; exit 2 ;;
esac
