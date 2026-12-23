"""
Check the rules of the registry that its JSON schema cannot express.

Each key must be a canonical PURL:

- Must be parsable by packageurl-python
- Must not have version fields
- Roundtrips cleanly through normalization

Entries must reference each other consistently:

- `alias_of` points to another entry, which is canonical (not an alias itself).
- `pkg:virtual/` entries can only be aliases of `pkg:virtual/` entries.
- Aliases do not have `provides`: they inherit it from the entry they are an alias of.
- `provides` only lists `pkg:virtual/` entries, and `pkg:virtual/` entries have no `provides`.
"""

import json
import sys
from pathlib import Path

from packageurl import PackageURL


def lint_key(purl: str) -> list[str]:
    try:
        parsed = PackageURL.from_string(purl)
    except ValueError as exc:
        return [f"'{purl}' is not a valid PURL: {exc}"]
    errors = []
    if parsed.version:
        errors.append(f"'{purl}' must not have a version.")
    if (normalized := parsed.to_string()) != purl:
        errors.append(f"'{purl}' is not in normalized form. Use '{normalized}'.")
    for part in (parsed.namespace, parsed.name):
        if part and part != part.lower():
            errors.append(
                f"'{purl}' must be lowercase, except for qualifiers and subpath."
            )
            break
    return errors


def lint_description(purl: str, definition: dict) -> list[str]:
    if "description" not in definition:
        if definition.get("alias_of"):
            return []
        return [f"{purl} needs either 'description' or 'alias_of'"]
    errors = []
    description = definition["description"]
    if not description:
        errors.append(f"Description for '{purl}' cannot be empty")
    if description != description.strip():
        errors.append(
            f"Description for '{purl}' cannot contain leading or trailing whitespace"
        )
    if not description.rstrip().endswith((".", "!", "?")):
        errors.append(
            f"Description for '{purl}' must end with one of: `.`, `!`, or `?`"
        )
    return errors


def lint_references(purl: str, definition: dict, definitions: dict) -> list[str]:
    errors = []
    provides = definition.get("provides") or []
    if alias_of := definition.get("alias_of"):
        if alias_of == purl:
            errors.append(f"'{purl}' cannot be an alias of itself.")
        elif alias_of not in definitions:
            errors.append(
                f"'{purl}' is an alias of unknown '{alias_of}' (not in registry)."
            )
        elif definitions[alias_of].get("alias_of"):
            errors.append(
                f"'{purl}' is an alias of '{alias_of}', which is an alias too. "
                f"Use '{definitions[alias_of]['alias_of']}' (the root of the subgraph)."
            )
        is_virtual = purl.startswith("pkg:virtual/")
        if is_virtual and not alias_of.startswith("pkg:virtual/"):
            errors.append(
                f"'{purl}' is a virtual PURL and can only be an alias of another "
                f"'pkg:virtual/' entry, not '{alias_of}'."
            )
        elif not is_virtual and alias_of.startswith("pkg:virtual/"):
            errors.append(
                f"'{purl}' cannot be an alias of virtual '{alias_of}'. "
                "Use 'provides' in a canonical entry instead."
            )
        if provides:
            errors.append(
                f"'{purl}' is an alias and cannot have 'provides'. "
                f"Only canonical forms can have 'provides', and it's inherited, so there's no need."
            )
    if purl.startswith("pkg:virtual/") and provides:
        errors.append(f"'{purl}' is a virtual PURL and cannot have 'provides'.")
    for provided in provides:
        if not provided.startswith("pkg:virtual/"):
            errors.append(
                f"'{purl}' can only provide 'pkg:virtual/' PURLs, not '{provided}'."
            )
        elif provided not in definitions:
            errors.append(f"'{purl}' provides unknown '{provided}'.")
    return errors


def lint(path: Path) -> list[str]:
    definitions = json.loads(path.read_text())["definitions"]
    errors = []
    for purl, definition in definitions.items():
        errors.extend(lint_key(purl))
        errors.extend(lint_description(purl, definition))
        errors.extend(lint_references(purl, definition, definitions))
    return errors


def main(paths: list[str]) -> int:
    exit_code = 0
    for path in paths:
        for error in lint(Path(path)):
            print(f"{path}: {error}")
            exit_code = 1
    return exit_code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
