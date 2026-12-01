"""Offline resource contract regression in one isolated temporary directory."""
import importlib.util
import importlib.machinery
import json
import os
from pathlib import Path
import tempfile
from unittest.mock import patch
from resource_fixture import create

helper_path = Path(__file__).with_name("medaka-models")
if not helper_path.is_file():
    helper_path = Path("/usr/local/bin/medaka-models")
loader = importlib.machinery.SourceFileLoader("helper", str(helper_path))
spec = importlib.util.spec_from_loader(loader.name, loader)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def rejected(function):
    try:
        function()
    except (ValueError, OSError) as exc:
        assert str(exc)
        return
    raise AssertionError("bad resource accepted")


with tempfile.TemporaryDirectory(prefix="medaka-contract-") as tmp:
    base = Path(tmp)
    rec = create(base)
    root = base / "root"
    rejected(lambda: mod.install(root, rec))
    mod.install(root, rec, base / "archive")
    mod.install(root, rec, base / "archive")
    mod.verify_root(root)
    member = root / rec["id"]
    before = {p.name: mod.digest(p) for p in member.iterdir()}
    assert member.stat().st_mode & 0o777 == 0o755
    assert all(p.stat().st_mode & 0o777 == 0o644 for p in member.iterdir())
    bad = dict(rec, id="second-v1")
    for filename in ("READY", "SHA256SUMS", "recipe.json", "fixture_model_pt.tar.gz", "RESOURCE_LICENSE.txt"):
        p = member / filename
        original = p.read_bytes()
        p.write_bytes(b"corrupt")
        rejected(lambda: mod.verify_root(root))
        rejected(lambda: mod.install(root, bad, base / "archive", force=True))
        assert not (root / bad["id"]).exists()
        assert p.read_bytes() == b"corrupt"
        p.write_bytes(original)
    cache = base / ".root.medaka-cache"
    blob = cache / (rec["files"][0]["checksum"].replace(":", "-") + ".download")
    partial = blob.with_suffix(".partial")
    blob.unlink()
    partial.touch()
    mod.install(root, bad, base / "archive")
    assert not partial.exists()
    mod.install(root, bad, base / "archive")
    third = dict(rec, id="third-v1")
    blob.write_bytes(b"bad-cache")
    rejected(lambda: mod.install(root, third, base / "archive"))
    mod.install(root, third, base / "archive", force=True)
    mod.verify_root(root)
    with patch.object(mod.shutil, "disk_usage", return_value=type("Disk", (), {"free": 0})()):
        rejected(lambda: mod.install(root, dict(rec, id="no-space"), base / "archive"))
    assert not (root / "no-space").exists()
    sibling = root / "dangling"
    sibling.symlink_to(base / "missing")
    rejected(lambda: mod.verify_root(root))
    rejected(lambda: mod.install(root, dict(rec, id="fourth-v1"), base / "archive", force=True))
    assert sibling.is_symlink()
    sibling.unlink()
    assert before == {p.name: mod.digest(p) for p in member.iterdir()}
    for key, value in (("size", True), ("checksum", "sha256:bad"), ("filename", "../escape.pt"),
                       ("url", "http://example.invalid/a.pt")):
        item = dict(rec["files"][0], **{key: value})
        rejected(lambda item=item: mod.recipe_check(dict(rec, files=[item])))
    for item in mod.catalog().values():
        mod.recipe_check(item)
        rejected(lambda item=item: mod.recipe_check(dict(item, version="wrong")))
print("MEDAKA_RESOURCE_CONTRACT_PASS")
