"""Generate the source inventory without importing Flask."""

import argparse
import ast
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "documentation" / "reference" / "inventaire.md"
JS_FUNCTION = re.compile(r"\bfunction\s+([\w$]+)\s*\(([^()]*)\)")
JINJA = re.compile(r'{%\s*(extends|include|block)\s+["\']?([^\s"\']+)')
HTML_ID = re.compile(r'\bid="([^"{}]+)"')
SCRIPT_FILE = re.compile(r"""filename\s*=\s*['"]([^'"]+\.js)['"]""")
CSS_VARIABLE = re.compile(r"^\s+(--[\w-]+):", re.MULTILINE)


def source(path, line=None):
    """Build a relative link to a file or definition."""
    suffix = f"#L{line}" if line else ""
    return f"[{path.as_posix()}](../../{path.as_posix()}{suffix})"


def definitions(nodes, prefix=""):
    """Include methods and named functions inside a block."""
    for node in nodes:
        if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            name = prefix + node.name
            yield name, node
            yield from definitions(node.body, name + ".")
        else:
            yield from definitions(ast.iter_child_nodes(node), prefix)


def direct_nodes(node):
    """Walk the body without including nested function bodies."""
    for child in ast.iter_child_nodes(node):
        if not isinstance(child, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            yield child
            yield from direct_nodes(child)


def python_symbols(path, content):
    """Render signatures, docstrings, decorators, calls, and SQLAlchemy columns."""
    module = ast.parse(content, filename=str(path))
    summary = ast.get_docstring(module)
    lines = [f"### {source(path)}", ""]
    if summary:
        lines.extend([summary, ""])
    for name, node in definitions(module.body):
        if isinstance(node, ast.ClassDef):
            bases = ", ".join(ast.unparse(base) for base in node.bases)
            signature = name + (f"({bases})" if bases else "")
        else:
            annotation = f" → {ast.unparse(node.returns)}" if node.returns else ""
            signature = f"{name}({ast.unparse(node.args)}){annotation}"
        lines.extend([f"#### [{signature}](../../{path.as_posix()}#L{node.lineno})", ""])
        doc = ast.get_docstring(node)
        if doc:
            lines.extend([doc, ""])
        badges = [ast.unparse(item) for item in node.decorator_list]
        if badges:
            lines.extend(["Decorators · " + ", ".join(f"`{item}`" for item in badges), ""])
        if isinstance(node, ast.ClassDef):
            fields = [
                ast.unparse(stmt.targets[0])
                for stmt in node.body
                if isinstance(stmt, ast.Assign) and isinstance(stmt.value, ast.Call)
                and ast.unparse(stmt.value.func) == "db.Column"
            ]
            if fields:
                lines.extend(["Columns · " + ", ".join(f"`{field}`" for field in fields), ""])
            continue
        nodes = list(direct_nodes(node))
        calls = dict.fromkeys(ast.unparse(op.func) for op in nodes if isinstance(op, ast.Call))
        if calls:
            lines.extend(["Calls in the body · " + ", ".join(f"`{call}`" for call in list(calls)[:12]), ""])
        exits = [item.lineno for item in nodes if isinstance(item, ast.Return)]
        if exits:
            links = ", ".join(f"[L{line}](../../{path.as_posix()}#L{line})" for line in exits)
            lines.extend(["Return sites · " + links, ""])
    return lines


def javascript_symbols(path, content):
    """Index named function declarations, including local functions."""
    lines = [f"### {source(path)}", ""]
    for match in JS_FUNCTION.finditer(content):
        line = content.count("\n", 0, match.start()) + 1
        args = " ".join(match.group(2).split())
        lines.append(f"- `{match.group(1)}({args})` — {source(path, line)}")
    if len(lines) == 2:
        lines.append("Runs at script load or from an anonymous handler.")
    return [*lines, ""]


def template_symbols(path, content):
    """Index Jinja blocks, DOM IDs, and template scripts."""
    sections = [
        f"`{kind} {name}`" for kind, name in JINJA.findall(content)
    ]
    selectors = [f"`#{name}`" for name in dict.fromkeys(HTML_ID.findall(content))]
    scripts = [f"`{name}`" for name in dict.fromkeys(SCRIPT_FILE.findall(content))]
    return [
        f"### {source(path)}",
        "",
        "- Jinja · " + (", ".join(sections) or "fragment with no blocks"),
        "- DOM IDs · " + (", ".join(selectors) or "no fixed IDs"),
        "- Scripts · " + (", ".join(scripts) or "scripts loaded by the parent template"),
        "",
    ]


def inventory():
    """Build stable Markdown from the repository."""
    groups = [
        ("Python", [ROOT / "app.py", *sorted((ROOT / "internal").rglob("*.py")), ROOT / "packaging" / "launcher.py", ROOT / "tests" / "test_flows.py"], python_symbols),
        ("JavaScript", [*sorted((ROOT / "static").glob("*.js")), *sorted((ROOT / "internal" / "auth" / "static").glob("*.js"))], javascript_symbols),
        ("HTML and Jinja", [*sorted((ROOT / "templates").rglob("*.html")), *sorted((ROOT / "internal" / "auth").rglob("*.html"))], template_symbols),
    ]
    lines = [
        "# Source inventory",
        "",
        "This inventory is generated from current files. See the [guide](README.md) for user flows, side effects, and conventions.",
        "",
        "Python sections show the first twelve distinct calls from each definition. Decorators show how routes and commands are wired. JavaScript sections index named declarations. See the [JavaScript guide](javascript.md) for anonymous callbacks.",
        "",
    ]
    for title, files, render in groups:
        lines.extend([f"## {title}", ""])
        for absolute in files:
            content = absolute.read_text(encoding="utf-8")
            lines.extend(render(absolute.relative_to(ROOT), content))
    lines.extend(["## CSS variables", ""])
    for path in (Path("static/style.css"), Path("documentation/style.css")):
        content = (ROOT / path).read_text(encoding="utf-8")
        names = dict.fromkeys(CSS_VARIABLE.findall(content))
        lines.extend([f"### {source(path)}", "", ", ".join(f"`{name}`" for name in names), ""])
    return "\n".join(lines)


def main():
    """Write the inventory or report differences without editing the repository."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify that the inventory is current.")
    args = parser.parse_args()
    expected = inventory()
    if args.check:
        if not REFERENCE.is_file() or REFERENCE.read_text(encoding="utf-8") != expected:
            parser.exit(1, "The inventory is out of date. Run python3 documentation/generer_reference.py.\n")
    else:
        REFERENCE.write_text(expected, encoding="utf-8")


if __name__ == "__main__":
    main()
