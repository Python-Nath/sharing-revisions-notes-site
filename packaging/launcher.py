"""Standalone entry point for Linux executables."""

import argparse
import os
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="Serveur de fiches de révision")
    parser.add_argument("--data-dir", type=Path, default=Path(os.environ.get("SITE_DATA_DIR", "instance")))
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    os.environ["SITE_DATA_DIR"] = str(args.data_dir.resolve())
    from app import app

    if args.command:
        from flask.cli import ScriptInfo
        app.cli.main(args.command, obj=ScriptInfo(create_app=lambda: app), prog_name=parser.prog)
        return
    from waitress import serve
    serve(app, host=args.host, port=args.port, max_request_body_size=app.config["MAX_CONTENT_LENGTH"])


if __name__ == "__main__":
    main()
