"""Frozen manuscript inputs. No gold annotations or network access required."""

import json
from hashlib import sha256
from pathlib import Path

DATA = Path(__file__).resolve().parent
CURRENT = "v0.4.1"
ARCHIVE = "v0.4"


def load_inputs(bundle=CURRENT):
    if bundle not in (ARCHIVE, CURRENT):
        raise ValueError(f"Unknown bundle {bundle}")
    manifest = json.loads((DATA / "sources_v041.json").read_text(encoding="utf-8"))
    inputs = {}
    for pid, record in manifest.items():
        text = (DATA / "papers" / f"{pid}.md").read_text(encoding="utf-8")
        if sha256(text.encode()).hexdigest() != record["base_sha256"]:
            raise ValueError(f"Changed frozen source for {pid}")
        if bundle == CURRENT:
            lines = text.splitlines(keepends=True)
            for start, stop, replacement in reversed(record["edits"]):
                lines[start:stop] = [replacement]
            text = "".join(lines)
            if sha256(text.encode()).hexdigest() != record["input_sha256"]:
                raise ValueError(f"Corrupt input delta for {pid}")
        inputs[pid] = text
    return inputs
