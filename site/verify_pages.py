"""Verify Furatena's Pages artifact and keep old bookmarks usable."""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

site = Path(__file__).resolve().parent
output = Path(os.environ.get("FURA_OUTPUT_ROOT", site)).resolve()
public = output / "pages"
prefix = "/rosettes/"
origin = "https://lbliii.github.io" + prefix


def stage() -> None:
    """Package only browser assets and portable metadata for GitHub Pages."""
    # Keep the original export (including its build manifest) intact for inspection.
    shutil.copytree(
        output / "public",
        public,
        ignore=shutil.ignore_patterns(
            "__pycache__", "*.py", "*.pyc", "AGENTS.md", "export.manifest.json"
        ),
    )
    root = site.parent.as_posix() + "/"
    for metadata in public.rglob("*.json"):
        text = metadata.read_text()
        if root in text:
            portable = text.replace(root, "")
            json.loads(portable)
            metadata.write_text(portable)


def verify_first_example() -> None:
    """Keep the copyable script and the homepage tied to the publisher's PyPI wheel."""
    from rosettes import highlight

    def python_blocks(path: Path) -> list[str]:
        return re.findall(r"^```python\n(.*?)^```$", path.read_text(), re.MULTILINE | re.DOTALL)

    content = site / "content"
    result, script, *_ = python_blocks(content / "docs/get-started/quickstart.md")
    if python_blocks(site.parent / "README.md")[:2] != [result, script]:
        raise ValueError("README and quickstart examples disagree")

    fragment = highlight(result.rstrip("\n"), "python")
    if fragment not in (public / "index.html").read_text():
        raise ValueError("Homepage sample differs from the published formatter")

    with tempfile.TemporaryDirectory() as directory:
        example = Path(directory) / "example.py"
        example.write_text(script)
        subprocess.run([sys.executable, "-I", str(example)], cwd=directory, check=True)
        page = (example.parent / "greeting.html").read_text()
    if fragment not in page or not all(
        f".rosettes .syntax-{role}" in page
        for role in ("declaration", "variable", "control", "string")
    ):
        raise ValueError("Quickstart page lacks the greeting or its CSS")


def verify_product_pages() -> None:
    """Check the frozen view, cross-links and searchable Markdown for product pages."""
    home = (public / "index.html").read_text()
    required = (
        'class="engraving"',
        'class="nav-search-trigger"',
        "data-fura-theme-switch",
        'name="inks"',
        'name="selector"',
        "syntax-declaration",
        ".kd",
    )
    for marker in required:
        if marker not in home:
            raise ValueError(f"Missing engraving homepage element {marker}")
    # Use the publisher's actual mount. A loose file outside the pack is insufficient.
    pack = "docs-presentation/engraving/"
    stylesheet = f"{prefix}{pack}styles/product.css"
    if "↗" in home:
        raise ValueError("Remove redundant link arrows from the homepage")
    missing = (public / "404.html").read_text()
    for marker in (
        stylesheet,
        'class="engraving inner site-chrome"',
        'name="robots" content="noindex',
        'id="error-headline"',
        f'href="{prefix}"',
        f'href="{prefix}search/"',
    ):
        if marker not in missing:
            raise ValueError(f"Missing 404 page element {marker}")
    if "/errors/suggest" in missing:
        raise ValueError("Static 404 page requires a live suggestion endpoint")
    # A valid marketing page alone does not guarantee a themed reader.
    for section in ("docs", "api"):
        reader = (public / section / "index.html").read_text()
        if any(
            marker in reader
            for marker in (
                'name="furatena:presentation-skin"',
                "data-fura-theme-use=",
                "/docs-theme/local/skin/",
            )
        ):
            raise ValueError(f"Unexpected skin in {section}. Use the Docs layout directly.")
        for marker in (
            stylesheet,
            'class="engraving inner site-chrome"',
            'class="pathways"',
            f'href="{prefix}docs/"',
            f'href="{prefix}api/"',
            "data-reader-guide",
            "data-reader-bar",
            "data-fura-theme-switch",
            f"{prefix}docs-theme/local/js/docs-enhance.js",
            f"{prefix}docs-theme/local/js/fura-theme.js",
            "data-reader-focus",
            'id="reader-formats"',
            'id="reader-links"',
            'id="reader-agent"',
        ):
            if marker not in reader:
                raise ValueError(f"Missing {section} reader element {marker}")
        if "Set up Furatena" in reader or 'href="/platform/"' in reader:
            raise ValueError(f"Unexpected publisher navigation in {section}")
    for name in (
        "styles/product.css",
        "branding/vermilion.webp",
        "branding/marine.webp",
        "branding/orchid.webp",
    ):
        asset = public / pack / name
        if f"{prefix}{pack}{name}" not in home or not asset.is_file() or not asset.stat().st_size:
            raise ValueError(f"Missing engraving asset or link for {name}")
    # The content-only check cannot resolve modules generated during export.
    api = (public / "api/index.html").read_text()
    for module in ("rosettes/", "rosettes/formatters/", "rosettes/lexers/", "rosettes/themes/"):
        if f'href="./{module}"' not in api or not (public / "api" / module / "index.html").is_file():
            raise ValueError(f"Missing module link or destination for {module}")
    entries = json.loads((public / "search.json").read_text())["entries"]
    indexed = {urlsplit(entry["url"]).path for entry in entries}
    for section in ("product", "use-cases"):
        overview = (public / section / "index.html").read_text()
        for source in (site / "content" / section).glob("*.md"):
            slug = section if source.stem == "_index" else f"{section}/{source.stem}"
            path = f"{prefix}{slug}/"
            html = (public / slug / "index.html").read_text()
            if stylesheet not in html or 'class="engraving inner"' not in html:
                raise ValueError(f"Missing product theme for {path}")
            if 'class="intro"' not in html or not (public / slug / "index.md").stat().st_size:
                raise ValueError(f"Incomplete product view for {path}")
            if path not in indexed or f'href="{path}"' not in home:
                raise ValueError(f"Missing search entry or home link for {path}")
            if slug != section and f'href="{path}"' not in overview:
                raise ValueError(f"Missing overview link for {path}")


def verify() -> None:
    verify_first_example()
    verify_product_pages()
    catalog = json.loads((public / "catalog.json").read_text())
    if not catalog["pages"] or not (public / "search.json").stat().st_size:
        raise ValueError("Empty documentation export")
    for page in catalog["pages"]:
        url = page["url"]
        if not url.startswith(prefix):
            raise ValueError(f"Unexpected project URL {url}")
        folder = public / url.removeprefix(prefix)
        if not (folder / "index.html").is_file():
            raise ValueError(f"Missing HTML for {url}")
    for route in ("", "docs/", "docs/get-started/"):
        index = public / route / "index.html"
        canonical = f'rel="canonical" href="{origin}{route}"'
        if canonical not in index.read_text() or not (index.parent / "index.md").is_file():
            raise ValueError(f"Check canonical URL and Markdown for {index}")
    for name in ("llms.txt", "sitemap.xml"):
        if not (public / name).stat().st_size:
            raise ValueError(f"Empty {name}")


def forward(source: str, target: str) -> None:
    # Never overwrite a canonical document or silently redirect to a missing page.
    output = public / source / "index.html"
    destination = public / urlsplit(target).path / "index.html"
    if not output.resolve().is_relative_to(public) or not destination.resolve().is_relative_to(
        public
    ):
        raise ValueError("Expected paths inside the export")
    if not destination.is_file() or output.exists():
        raise ValueError(f"Invalid forwarding rule {source} -> {target}")
    output.parent.mkdir(parents=True, exist_ok=True)
    url = escape(prefix + target)
    output.write_text(
        '<!doctype html><meta charset="utf-8"><title>Documentation moved</title>'
        '<meta name="robots" content="noindex">'
        f'<link rel="canonical" href="{escape(origin + target)}">'
        f'<meta http-equiv="refresh" content="0;url={url}">'
        f'<a href="{url}">Continue to the documentation</a>\n'
    )


if __name__ == "__main__":
    stage()
    verify()
    for rule in (site / "legacy-urls.tsv").read_text().splitlines():
        forward(*rule.split("\t"))
