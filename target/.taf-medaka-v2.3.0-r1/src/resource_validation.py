#!/usr/bin/env python3
"""One offline integrity contract for Medaka model installation and discovery."""
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
from urllib.parse import urlsplit

SCHEMA = "taffish.medaka.models.v1"
CATALOG_VERSION = "medaka-2.3.0-31e396157d6e"
SAFE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,150}\Z")
FIXED = {"FORMAT", "recipe.json", "RESOURCE_LICENSE.txt", "SHA256SUMS", "READY"}


def catalog():
    return json.loads(Path(__file__).with_name("resource_catalog.json").read_text(encoding="utf-8"))


def https_url(value):
    u = urlsplit(value)
    if u.scheme != "https" or not u.netloc or u.username or u.password or u.query or u.fragment:
        raise ValueError("source/license URL must be HTTPS without credentials/query/fragment")


def recipe_check(rec):
    fields = {"id", "version", "files", "license", "attribution", "license_url", "source"}
    if not isinstance(rec, dict) or set(rec) != fields:
        raise ValueError("model recipe fields must be exactly: " + ", ".join(sorted(fields)))
    for key in fields - {"files"}:
        if not isinstance(rec[key], str) or not rec[key].strip() or any(ord(c) < 32 for c in rec[key]):
            raise ValueError("missing/invalid recipe text: " + key)
    if not SAFE.fullmatch(rec["id"]):
        raise ValueError("unsafe resource ID")
    https_url(rec["source"])
    https_url(rec["license_url"])
    if not isinstance(rec["files"], list) or len(rec["files"]) != 1:
        raise ValueError("a model needs exactly one _model_pt.tar.gz file")
    names = set()
    for item in rec["files"]:
        if not isinstance(item, dict) or set(item) != {"filename", "url", "size", "checksum"}:
            raise ValueError("invalid model file fields")
        if not SAFE.fullmatch(item["filename"]) or not item["filename"].endswith("_model_pt.tar.gz") or item["filename"] in names:
            raise ValueError("missing/duplicate/unsafe model filename")
        names.add(item["filename"])
        if type(item["size"]) is not int or item["size"] <= 0:
            raise ValueError("file size must be a positive byte count")
        if not isinstance(item["checksum"], str) or not re.fullmatch(r"sha256:[a-f0-9]{64}", item["checksum"]):
            raise ValueError("model checksum must be sha256:<64 hex>")
        https_url(item["url"])
    known = catalog().get(rec["id"])
    if known is not None and rec != known:
        raise ValueError("catalog identity differs; use the exact fixed member")
    return rec


def _open_file(name, directory=None):
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
    if not stat.S_ISREG(os.fstat(fd).st_mode):
        os.close(fd)
        raise ValueError("not a regular model file: " + str(name))
    return fd


def _hash(stream):
    h = hashlib.sha256()
    for block in iter(lambda: stream.read(1024 * 1024), b""):
        h.update(block)
    return h.hexdigest()


def digest(path):
    with os.fdopen(_open_file(path), "rb") as stream:
        return _hash(stream)


def valid_data(path, rec):
    with os.fdopen(_open_file(path), "rb") as stream:
        return os.fstat(stream.fileno()).st_size == rec["size"] and "sha256:" + _hash(stream) == rec["checksum"]


def _read(fd, name):
    with os.fdopen(_open_file(name, fd), "rb") as stream:
        data = stream.read(1024 * 1024 + 1)
    if len(data) > 1024 * 1024:
        raise ValueError("resource metadata too large")
    return data.decode("utf-8")


def license_text(rec):
    text = rec["license"] + "\n" + rec["attribution"] + "\n" + rec["source"] + "\n" + rec["license_url"] + "\n"
    if rec["id"] in catalog():
        text += "\n" + Path(__file__).with_name("MEDAKA-LICENSE.txt").read_text(encoding="utf-8")
    return text


def verify_fd(fd, name, expected=None):
    rec = recipe_check(json.loads(_read(fd, "recipe.json")))
    if name != rec["id"] or (expected is not None and rec != expected):
        raise ValueError("model ID/recipe differs; choose a new ID/root")
    fresh = os.open(".", os.O_RDONLY | os.O_DIRECTORY, dir_fd=fd)
    try:
        names = set(os.listdir(fresh))
    finally:
        os.close(fresh)
    model_files = {item["filename"] for item in rec["files"]}
    if names != FIXED | model_files:
        raise ValueError("unexpected/missing model files: " + name)
    if _read(fd, "FORMAT") != SCHEMA + "\n":
        raise ValueError("resource schema mismatch")
    inventory = _read(fd, "SHA256SUMS")
    if _read(fd, "READY") != hashlib.sha256(inventory.encode()).hexdigest() + "\n":
        raise ValueError("invalid READY receipt")
    wanted = (FIXED - {"SHA256SUMS", "READY"}) | model_files
    files = {item["filename"]: item for item in rec["files"]}
    seen = set()
    for line in inventory.splitlines():
        m = re.fullmatch(r"([a-f0-9]{64})  ([A-Za-z0-9][A-Za-z0-9._-]{0,150})", line)
        if not m or m[2] not in wanted or m[2] in seen:
            raise ValueError("invalid resource inventory")
        with os.fdopen(_open_file(m[2], fd), "rb") as stream:
            info = os.fstat(stream.fileno())
            checksum = _hash(stream)
            if checksum != m[1]:
                raise ValueError("resource checksum mismatch: " + m[2])
            if m[2] in files:
                item = files[m[2]]
                if info.st_size != item["size"] or "sha256:" + checksum != item["checksum"]:
                    raise ValueError("model source identity mismatch: " + m[2])
        seen.add(m[2])
    if seen != wanted:
        raise ValueError("incomplete resource inventory")
    if _read(fd, "RESOURCE_LICENSE.txt") != license_text(rec):
        raise ValueError("resource license/source mismatch")
    return rec


def verify_member(member, expected=None):
    fd = os.open(member, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        return verify_fd(fd, member.name, expected)
    finally:
        os.close(fd)


def verify_root(root):
    fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        members = sorted(os.listdir(fd))
        if not members:
            raise ValueError("empty resource root")
        result = []
        for name in members:
            child = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            try:
                result.append(verify_fd(child, name))
            finally:
                os.close(child)
        return result
    finally:
        os.close(fd)


if __name__ == "__main__":
    try:
        if len(sys.argv) != 2:
            raise ValueError("usage: resource_validation.py ROOT")
        verify_root(Path(sys.argv[1]).resolve(strict=True))
    except (ValueError, OSError, TypeError, KeyError) as exc:
        print("MEDAKA_RESOURCE_ERROR " + str(exc), file=sys.stderr)
        sys.exit(2)
