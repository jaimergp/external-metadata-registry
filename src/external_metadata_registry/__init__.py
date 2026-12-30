"""
Data-only distribution of https://github.com/jaimergp/external-metadata-registry.

Use VN_* constants to get paths to key files, then `json.loads(X.read_text())`
"""

from importlib.resources import files as _files

V1_REGISTRY = _files(__name__) / "v1" / "registry.json"
V1_SCHEMA = _files(__name__) / "v1" / "registry.schema.json"
V2_REGISTRY = _files(__name__) / "v2" / "registry.json"
V2_SCHEMA = _files(__name__) / "v2" / "registry.schema.json"
