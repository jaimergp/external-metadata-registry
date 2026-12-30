#!/usr/bin/env python
"""
Render the registry as a self-contained HTML page in `_site/index.html`.

The image for social previews is copied next to it.
"""

import os
import shutil
import subprocess
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined
from markdown_it import MarkdownIt
from markupsafe import Markup
from schema import OUTPUT_DIR, SCHEMA_VERSION, DefinitionListModel

HERE = Path(__file__).parent
SITE_DIR = HERE / ".." / "_site"
SOCIAL_PREVIEW = HERE / ".." / "assets" / "social-preview.png"
# Raw HTML in the descriptions is escaped, not rendered
MARKDOWN = MarkdownIt("commonmark", {"html": False})


def github_url(purl: str) -> str | None:
    "Repository of `pkg:github/owner/name` PURLs without qualifiers or subpath."
    prefix, _, repo = purl.partition("pkg:github/")
    if not prefix and repo.count("/") == 1 and not set("?#") & set(repo):
        return f"https://github.com/{repo}"
    return None


def group_of(purl: str) -> str:
    "`Packages`, or `Virtual <category>s` for `pkg:virtual/<category>/<name>`."
    if purl.startswith("pkg:virtual/"):
        return f"Virtual {purl.split('/')[1]}s"
    return "Packages"


def collect_groups(registry: DefinitionListModel) -> dict[str, list[dict]]:
    "Canonical entries by group, with their providers resolved."
    entries = {
        purl: {
            "purl": purl,
            "description": definition.description,
            "provides": definition.provides or [],
            "provided_by": [],
            # The schema allows any scheme, but e.g. `javascript:` must not become a link
            "urls": [
                str(url)
                for url in definition.urls or []
                if url.scheme in ("http", "https")
            ],
        }
        for purl, definition in registry.definitions.items()
        if not definition.alias_of
    }
    for purl, definition in registry.definitions.items():
        for virtual in definition.provides or []:
            entries[virtual]["provided_by"].append(purl)
    groups = {"Packages": []}
    for purl, entry in entries.items():
        groups.setdefault(group_of(purl), []).append(entry)
    return groups


def last_commit() -> tuple[str, str]:
    "Hash and date (UTC, as YYYY.MM.DD) of the commit the site is built from."
    output = subprocess.check_output(
        ["git", "log", "-1", "--format=%H %cd", "--date=format-local:%Y.%m.%d"],
        cwd=HERE,
        env={**os.environ, "TZ": "UTC"},
        text=True,
    )
    commit, date = output.split()
    return commit, date


def main():
    registry = DefinitionListModel.model_validate_json(
        (OUTPUT_DIR / "registry.json").read_text(encoding="utf-8")
    )
    env = Environment(
        loader=FileSystemLoader(HERE),
        autoescape=True,
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
    )
    env.filters["markdown"] = lambda text: Markup(MARKDOWN.renderInline(text))
    env.filters["github_url"] = github_url
    env.filters["group_of"] = group_of
    commit, date = last_commit()
    html = env.get_template("site.html.jinja").render(
        groups=collect_groups(registry),
        aliases={
            purl: definition.alias_of
            for purl, definition in registry.definitions.items()
            if definition.alias_of
        },
        version=SCHEMA_VERSION,
        commit=commit,
        date=date,
    )
    SITE_DIR.mkdir(exist_ok=True)
    (SITE_DIR / "index.html").write_text(html, encoding="utf-8")
    shutil.copy(SOCIAL_PREVIEW, SITE_DIR)


if __name__ == "__main__":
    main()
