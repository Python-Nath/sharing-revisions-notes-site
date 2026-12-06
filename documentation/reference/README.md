# Revision Notes Site reference

The [project README](../../README.md) covers installation and day-to-day operations. This reference explains how the application works and how to change it safely.

| Guide | Coverage |
| --- | --- |
| [Python and Flask](python.md) | Request flow, blueprints, access checks, SQLite and individual definitions |
| [HTML and Jinja](html.md) | Page structure, forms, templates, blocks and DOM contracts |
| [CSS](css.md) | Themes, controls, layouts, responsive behavior and visual checks |
| [JavaScript](javascript.md) | HTTP requests, events, navigation, rendering and each runtime script |
| [Shell scripts and CI](scripts.md) | Installation, deployment, recovery, scheduled tasks and releases |
| [Source inventory](inventaire.md) | Signatures, routes, decorators, calls, fields, Jinja blocks and CSS tokens |

## Follow a feature from server to screen

1. Find the route and its decorators in the source inventory.
2. Follow the template passed to `render_template`. Identify the form names, DOM IDs and scripts the page uses.
3. Check how the script submits the request, interprets errors and updates the DOM.
4. Verify the browser result in all themes and at narrow and wide viewport sizes.
5. Update these guides and regenerate the inventory when source code changes.

```sh
python3 documentation/generer_reference.py
python3 documentation/generer_reference.py --check
venv/bin/python tests/test_flows.py
```

To rebuild the searchable HTML pages, install the optional documentation dependency with `python3 -m pip install markdown-it-py`, then run `python3 documentation/build_viewer.py`. Use `--check` to verify the generated viewers.

The inventory generator reads the repository without importing the application or installing extra packages. The inventory includes source links and is deterministic. Use the existing HTTP paths, CLI command names and data keys shown in the examples when operating an existing installation.
