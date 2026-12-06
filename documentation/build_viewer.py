"""Build the English offline and GitHub Pages reference viewers."""

import argparse
import html
import posixpath
import re
from pathlib import Path
from urllib.parse import urlsplit

from markdown_it import MarkdownIt


DIRECTORY = Path(__file__).resolve().parent
PROJECT = DIRECTORY.parent
SOURCE_URL = "https://github.com/Python-Nath/sharing-revisions-notes-site/blob/main/"
GUIDES = {
    "README.md": "overview",
    "python.md": "python",
    "html.md": "html",
    "css.md": "css",
    "javascript.md": "javascript",
    "scripts.md": "scripts",
    "inventaire.md": "inventory",
}
MARKDOWN = MarkdownIt("commonmark").enable("table")


def rewrite_links(tokens, published):
    """Keep guide navigation local and point source links at the right checkout."""
    for token in tokens:
        if token.type == "link_open":
            url = urlsplit(token.attrGet("href"))
            if not url.scheme and url.path:
                if url.path in GUIDES:
                    anchor = f"inventory-{url.fragment}" if url.fragment else GUIDES[url.path]
                    target = "#" + anchor
                else:
                    path = posixpath.normpath(posixpath.join("documentation/reference", url.path))
                    target = SOURCE_URL + path if published else posixpath.relpath(path, "documentation")
                    if url.fragment:
                        target += "#" + url.fragment
                token.attrSet("href", target)
        if token.children:
            rewrite_links(token.children, published)


def render_markdown(text, published):
    """Render a trusted reference file while escaping raw source HTML."""
    tokens = MARKDOWN.parse(text)
    rewrite_links(tokens, published)
    return MARKDOWN.renderer.render(tokens, MARKDOWN.options, {})


def build(published):
    """Compose the guides and expandable source inventory into a single page."""
    base = DIRECTORY / "reference"
    pages = []
    for name, anchor in GUIDES.items():
        text = (base / name).read_text(encoding="utf-8")
        if name != "inventaire.md":
            pages.append(f'<section class="reference-entry" id="{anchor}">{render_markdown(text, published)}</section>')
            continue
        pages.append('<section id="inventory"><h1>Source inventory</h1>')
        for group in re.split(r"^## ", text, flags=re.MULTILINE)[1:]:
            title = group.splitlines()[0]
            key = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
            pages.append(f'<h2 id="inventory-{key}">{html.escape(title)}</h2>')
            for entry in re.split(r"^### ", group, flags=re.MULTILINE)[1:]:
                label_link, _, body = entry.partition("\n")
                label = label_link.split("](", 1)[0].removeprefix("[")
                content = render_markdown(label_link + "\n\n" + body, published)
                pages.append(f'<details class="reference-entry"><summary>{html.escape(label)}</summary>{content}</details>')
        pages.append('</section>')
    return """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Revision Notes Site — Technical Reference</title>
  <link rel="stylesheet" href="style.css">
  <script src="search.js" defer></script>
</head>
<body>
  <a class="skip" href="#content">Skip to content</a>
  <header class="masthead">
    <strong>Revision Notes Site</strong>
    <nav aria-label="Reference sections">
      <a href="#overview">Overview</a><a href="#python">Python</a><a href="#html">HTML</a>
      <a href="#css">CSS</a><a href="#javascript">JavaScript</a><a href="#scripts">Scripts</a><a href="#inventory">Inventory</a>
    </nav>
    <label for="reference-search">Search guides and definitions</label>
    <input id="reference-search" type="search" placeholder="Route, template, function or script" autocomplete="off">
    <p id="reference-count" role="status" hidden></p>
  </header>
  <main id="content">
""" + "\n".join(pages) + "\n  </main>\n</body>\n</html>\n"


def main():
    """Publish both copies or check for stale generated files."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    outputs = {
        DIRECTORY / "index.html": build(published=False),
        PROJECT / "docs" / "index.html": build(published=True),
        PROJECT / "docs" / "style.css": (DIRECTORY / "style.css").read_text(encoding="utf-8"),
        PROJECT / "docs" / "search.js": (DIRECTORY / "search.js").read_text(encoding="utf-8"),
    }
    for path, content in outputs.items():
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8") != content:
                parser.exit(1, f"Out of date: {path.relative_to(PROJECT)}\n")
        else:
            path.write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()
