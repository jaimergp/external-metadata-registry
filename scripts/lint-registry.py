import json
import sys
from pathlib import Path

exit_code = 0

for path in sys.argv[1:]:
    path = Path(path)
    if path.parent.name == "v1":
        continue
    registry = json.loads(path.read_text())
    for purl, definition in registry["definitions"].items():
        if purl.startswith("pkg:virtual/") and definition.get("provides"):
            print(f"'{purl}' is a virtual PURL and cannot have 'provides'.")
            exit_code = 1

sys.exit(exit_code)
