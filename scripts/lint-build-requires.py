"""
Check that the `build` dependency group matches `build-system.requires` in pyproject.toml.

The release workflow builds without isolation, in an environment with the `build` group
as pinned in uv.lock. Hence, both lists must have the same requirements.
"""

import sys
import tomllib
from pathlib import Path


def main(path: str) -> int:
    pyproject = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    requires = set(pyproject["build-system"]["requires"])
    group = set(pyproject["dependency-groups"]["build"])
    for missing in sorted(requires - group):
        print(f"{path}: '{missing}' is missing in dependency-groups.build")
    for extra in sorted(group - requires):
        print(f"{path}: '{extra}' is missing in build-system.requires")
    return int(requires != group)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
