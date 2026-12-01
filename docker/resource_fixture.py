"""Tiny synthetic single-file models; never load them for scientific inference."""
import hashlib
import json
from pathlib import Path


def create(base):
    base = Path(base)
    archive = base / "archive"
    archive.mkdir(exist_ok=True)
    files = []
    for name in ("fixture_model_pt.tar.gz",):
        data = ("TAFFISH synthetic " + name + "\n").encode()
        (archive / name).write_bytes(data)
        files.append(dict(filename=name, url="https://example.invalid/" + name,
                          size=len(data), checksum="sha256:" + hashlib.sha256(data).hexdigest()))
    rec = dict(id="fixture-v1", version="1", files=files, license="CC0-1.0",
               attribution="TAFFISH synthetic test only", source="https://example.invalid/fixture/",
               license_url="https://creativecommons.org/publicdomain/zero/1.0/")
    (base / "recipe.json").write_text(json.dumps(rec))
    return rec
