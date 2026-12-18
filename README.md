# Registry external metadata

This repository prototypes a registry for [PEP-725](https://peps.python.org/pep-0725/)-adjacent list of well known PURLs

## Overview of contents

There's only one schema and one artifact stored as JSON documents in `data/v1/`:

- `data/v1/registry.schema.json`: Defines the list of canonical identifiers, and its most common "providers".
- `data/v1/registry.json`: A concrete example of how this schema applies to a real life scenario.

### Versioning

Clients (e.g. [`pyproject-external`](https://github.com/jaimergp/pyproject-external)) fetch these files from this repository's default branch, so their paths are part of the public interface. Schemas and data are versioned together in `data/vN/`, and each file declares its `schema_version` as a `"MAJOR.MINOR"` string, where `MAJOR` is the `N` of its directory. Clients must reject documents with a major version they do not know, and should warn about a newer minor version than the one they know.

- Small fixes (e.g. description typos) don't require a version change.
- Backwards compatible changes to the schema (e.g. a new optional field) require a bump in `SCHEMA_MINOR_VERSION` in `scripts/schema.py`. Regenerate the schema afterwards.
- Backwards incompatible changes (e.g. changing the identifier scheme) go into a new `vN+1/` directory: bump `SCHEMA_VERSION` in `scripts/schema.py` (resetting `SCHEMA_MINOR_VERSION` to 0), regenerate the schema, copy `registry.json` over (updating its `$schema` and `schema_version`), and add the corresponding `check-jsonschema` hook in `.pre-commit-config.yaml`. The previous `vN/` files stay in place but are no longer updated, to be removed once no supported client uses them.

> The `scripts/` folder hosts custom linting logic used in the `pre-commit` configuration file.

Once a new version is released, the immediately previous one is kept but will not receive any updates. Any older releases may be removed from the repository without further notice.

#### v2

- Published at `/data/v2/`.
- `schema_version: "2.0"`. Minor versions are backwards compatible.
- `definitions` is a `dict` that maps PURL strings to a `dict` with `description: str` and, optionally, `provides: PURL | list[PURL]`.
- `urls` was dropped`.

#### v1

- Published at `/data/v1/`. Frozen as of Dec 14th 2026.
- `schema_version: 1`
- `definitions` is a `list` of `dict` with `id: PURL`, `description: str` and, optionally, `provides: PURL | list[PURL]` and `urls: str | list[str]`.

## Design decisions

- A canonical identifier is defined in a registry by a `definitions` entry that does not provide any other `pkg:` identifier. If it only provides one or more `pkg:virtual/` identifiers, it is still considered canonical.

## Contributing

- Regenerate the schemas with `pixi run schemas` if necessary.

## Related projects

- [`external-metadata-mappings`](https://github.com/jaimergp/external-metadata-mappings): The PURLs in this registry are mapped to target ecosystem package manager identifiers in this repo. Also contains a Streamlit app to browse the catalog.
- [`external-deps-build`](https://github.com/rgommers/external-deps-build): CI workflows to
  build popular PyPI packages patched with the necessary `[external]` metadata.
- [`pyproject-external`](https://github.com/jaimergp/pyproject-external): Library and CLI to interact with [PEP 725](https://peps.python.org/pep-0725/) `[external]` metadata.
