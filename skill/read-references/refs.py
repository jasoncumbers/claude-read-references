#!/usr/bin/env python3
"""The references ledger: proof that every file a user handed over was actually read.

    refs.py status <folder>     list every reference file, read or UNREAD (new or changed since it was read)
    refs.py check  <folder>     exit 0 only when every file is read and every note is filled in; else list what's missing
    refs.py fields <folder>     print the note fields this folder uses

The ledger is <folder>/.refs-ledger.json. Each file is keyed by its MD5, so a file that changes counts as unread again.
Claude writes the notes into the ledger by hand (see SKILL.md); this script only lists and checks.

Ledger shape:
  {"fields": ["what", "layout", ...],                      # optional; defaults by kind (see DEFAULT_FIELDS)
   "files": {"<md5>": {"name": "a.png", "read": "2026-01-31", "count": 2,
                       "items": [{"label": "left tile", "box": [x0, y0, x1, y1], "what": "...", ...}]}}}
A file holding several references (a screenshot of a grid, a slide with three mockups) has one item per reference,
and "count" must equal the number of items.
"""
import hashlib
import json
import os
import sys

LEDGER = ".refs-ledger.json"
UNREADABLE = []
IMAGE = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".heic", ".bmp", ".tif", ".tiff", ".avif"}
SKIP = {LEDGER, ".DS_Store", "Thumbs.db", "desktop.ini"}
DEFAULT_FIELDS = {
    "image": ["what", "layout", "color", "light", "type", "detail", "idea"],
    "other": ["what", "structure", "voice", "detail", "idea"],
}
MIN_WORDS = 4


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load(folder):
    path = os.path.join(folder, LEDGER)
    if not os.path.exists(path):
        return {"files": {}}
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError("the ledger must be a JSON object with a \"files\" object inside")
    if not isinstance(data.setdefault("files", {}), dict):
        raise ValueError("\"files\" must be an object keyed by MD5")
    fields = data.get("fields")
    if fields is not None and not (isinstance(fields, list) and fields and all(isinstance(x, str) for x in fields)):
        raise ValueError("\"fields\" must be a list of names, like [\"what\", \"layout\"]")
    return data


def references(folder):
    out = []

    def unreadable(err):
        print(f"UNREADABLE {os.path.relpath(err.filename, folder)}: {err.strerror}")
        UNREADABLE.append(err.filename)

    for root, dirs, files in os.walk(folder, onerror=unreadable):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d != "_crops"]
        for name in sorted(files):
            if name in SKIP or name.startswith("."):
                continue
            path = os.path.join(root, name)
            if os.path.islink(path):
                print(f"SKIPPED  {os.path.relpath(path, folder)} is a link; copy the real file into the folder")
                continue
            if not os.path.isfile(path) or os.path.getsize(path) == 0:
                continue                              # empty files and odd entries aren't references
            out.append(path)
    return sorted(out)


def kind(path):
    return "image" if os.path.splitext(path)[1].lower() in IMAGE else "other"


def problems(entry, fields):
    """What's missing from one ledger entry, as short phrases (empty list = complete)."""
    found = []
    items = entry.get("items") or []
    if not isinstance(items, list) or not all(isinstance(i, dict) for i in items):
        return ["'items' must be a list of objects"]
    if not items:
        found.append("no items")
    if entry.get("count") != len(items):
        found.append(f"count {entry.get('count')} but {len(items)} items")
    for i, item in enumerate(items, 1):
        for field in fields:
            words = len(str(item.get(field) or "").split())
            if words < MIN_WORDS:
                found.append(f"item {i} '{field}' has {words} words (needs {MIN_WORDS}+)")
    return found


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("status", "check", "fields"):
        sys.exit(__doc__)
    cmd, folder = sys.argv[1], sys.argv[2]
    if not os.path.isdir(folder):
        sys.exit(f"No such folder: {folder}")
    try:
        ledger = load(folder)
    except (OSError, ValueError) as e:
        sys.exit(f"Can't read {os.path.join(folder, LEDGER)}: {e}")

    files = references(folder)
    if cmd == "fields":
        for k in ("image", "other"):
            print(f"{k}: {', '.join(ledger.get('fields') or DEFAULT_FIELDS[k])}")
        return 0

    if not files:
        print(f"No reference files found in {folder}.")
        return 1 if cmd == "check" else 0

    unread, incomplete, seen = [], [], {}
    for path in files:
        rel = os.path.relpath(path, folder)
        try:
            digest = md5(path)
        except OSError as e:
            unread.append(rel)
            print(f"UNREADABLE {rel}: {e.strerror}")
            continue
        if digest in seen:
            print(f"SAME AS   {rel} is identical to {seen[digest]} (shares its notes)")
            continue
        seen[digest] = rel
        entry = ledger["files"].get(digest)
        if not isinstance(entry, dict):
            entry = None
        fields = ledger.get("fields") or DEFAULT_FIELDS[kind(path)]
        if entry is None:
            unread.append(rel)
            if cmd == "status":
                print(f"UNREAD   {rel}  md5 {digest}")
            continue
        missing = problems(entry, fields)
        if missing:
            incomplete.append((rel, missing))
        if cmd == "status":
            print(f"{'read    ' if not missing else 'PARTIAL '} {rel}  ({len(entry.get('items') or [])} items)")

    total = len(seen) + sum(1 for r in unread if r not in seen.values())
    dupes = len(files) - total
    print(f"\n{total} files: {total - len(unread) - len(incomplete)} read, {len(incomplete)} partial, "
          f"{len(unread)} unread" + (f" ({dupes} identical copies not counted)" if dupes else ""))
    if cmd == "check":
        for rel in unread:
            print(f"UNREAD   {rel}")
        for rel, missing in incomplete:
            print(f"PARTIAL  {rel}: {'; '.join(missing)}")
        return 1 if (unread or incomplete or UNREADABLE) else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
