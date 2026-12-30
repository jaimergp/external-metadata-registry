# Registry external metadata

This repository prototypes a registry for [PEP-725](https://peps.python.org/pep-0725/)-adjacent list of well known PURLs

## Overview of contents

There's only one schema and one artifact per version, stored as JSON documents in `data/vN/`:

- `data/vN/registry.schema.json`: Defines the list of canonical identifiers, their aliases, and the virtual packages they provide.
- `data/vN/registry.json`: The registry itself.

### Versioning

Clients (e.g. [`pyproject-external`](https://github.com/jaimergp/pyproject-external)) fetch these files from this repository's default branch, so their paths are part of the public interface. Schemas and data are versioned together in `data/vN/`, and each file declares its `schema_version` as a `"MAJOR.MINOR"` string, where `MAJOR` is the `N` of its directory. Clients must reject documents with a major version they do not know, and should warn about a newer minor version than the one they know.

- Small fixes (e.g. description typos) don't require a version change.
- Backwards compatible changes to the schema (e.g. a new optional field) require a bump in `SCHEMA_MINOR_VERSION` in `scripts/schema.py`. Regenerate the schema afterwards.
- Backwards incompatible changes (e.g. changing the identifier scheme) go into a new `vN+1/` directory: bump `SCHEMA_VERSION` in `scripts/schema.py` (resetting `SCHEMA_MINOR_VERSION` to 0), regenerate the schema, copy `registry.json` over (updating its `$schema` and `schema_version`), and add the corresponding `check-jsonschema` hook in `.pre-commit-config.yaml`. The previous `vN/` files stay in place but are no longer updated, to be removed once no supported client uses them.

The `scripts/` folder hosts the schema generator and custom linting logic used in the `pre-commit` configuration file.

#### v2

- Published at `/data/v2/`.
- `schema_version: "2.0"`. Minor versions are backwards compatible.
- `definitions` is a `dict` that maps PURL strings to a `dict` with `description: str` and, optionally:
  - `alias_of: PURL`: the canonical entry this one is an alias of.
  - `provides: list[PURL]`: the `pkg:virtual/` entries this one provides.
  - `urls: list[str]`: links with more information.

#### v1

- Published at `/data/v1/`. Frozen as of Dec 14th 2026.
- `schema_version: 1`
- `definitions` is a `list` of `dict` with `id: PURL`, `description: str` and, optionally, `provides: PURL | list[PURL]` and `urls: str | list[str]`.

## Design decisions

- Keys are canonical PURLs: no version, lowercase namespace and name.
- A canonical identifier is a `definitions` entry without `alias_of`. An alias points to a canonical entry, never to another alias or itself.
- `pkg:virtual/` entries can only be aliases of other `pkg:virtual/` entries, and non-virtual entries can't be aliases of `pkg:virtual/` entries (use `provides` instead).
- Only canonical, non-virtual entries can have `provides` (always `pkg:virtual/` entries). Aliases inherit any `provides` values from their canonical entry.
- The pre-commit hooks checks most of these, but `pkg:virtual/` names need to be reviewed by hand.

## Website

`scripts/build-site.py` renders the latest version of the registry with the template in `scripts/site.html.jinja`. The result is a single HTML file, plus the image for social previews. Run `pixi run site` and open `_site/index.html` to see it locally.

The `site.yml` workflow publishes it to Github Pages on every push to `main`. In pull requests, the workflow run summary links to a preview.

## Contributing

- Regenerate the schemas with `pixi run schemas` if necessary.

## Related projects

- [`external-metadata-mappings`](https://github.com/jaimergp/external-metadata-mappings): The PURLs in this registry are mapped to target ecosystem package manager identifiers in this repo. Also contains a Streamlit app to browse the catalog.
- [`external-deps-build`](https://github.com/rgommers/external-deps-build): CI workflows to
  build popular PyPI packages patched with the necessary `[external]` metadata.
- [`pyproject-external`](https://github.com/jaimergp/pyproject-external): Library and CLI to interact with [PEP 725](https://peps.python.org/pep-0725/) `[external]` metadata.
