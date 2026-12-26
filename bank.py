#!/usr/bin/env python3
"""NEVER-TWICE BANK - a content bank that refuses duplicates by record.

The law: never the same quote twice, never the same post twice. Memory is
not a record, so this bank does not trust memory - every item is stored
with a fingerprint of its words, and the bank refuses anything whose
fingerprint is already on file.

The fingerprint ignores the disguises a repeat wears: capital letters,
extra spaces, and punctuation. "Stay curious!" and "stay  curious" are
the same item to this bank.

Usage:
  bank.py add   <bankfile> <id> <text...>
  bank.py check <bankfile> <text...>
  bank.py list  <bankfile>

add    stores the item; refuses (exit 1) if the words or the id are
       already in the bank.
check  exit 0 = fresh (never used), exit 1 = already used; prints the
       original entry when the words are already on file.
list   prints every item in the bank, oldest first.

Storage: one JSON file per bank, created on the first add. Entries are
append-only: no command edits or deletes an existing entry.
"""
import hashlib
import json
import os
import re
import sys
from datetime import date


def normalize(text):
    """Reduce text to the words themselves: lowercase, no punctuation,
    single spaces. Two texts that differ only in case, spacing, or
    punctuation normalize to the same string."""
    lowered = text.lower()
    no_punct = re.sub(r"[^\w\s]", " ", lowered, flags=re.UNICODE)
    return " ".join(no_punct.split())


def fingerprint(text):
    return hashlib.sha256(normalize(text).encode("utf-8")).hexdigest()


def load_bank(path):
    if not os.path.exists(path):
        return {"items": []}
    try:
        with open(path) as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError("could not read the bank file %s (%s)" % (path, exc))
    if not isinstance(data, dict) or not isinstance(data.get("items"), list):
        raise ValueError("the bank file %s does not hold a bank of items"
                         % path)
    for item in data["items"]:
        if not isinstance(item, dict):
            raise ValueError("the bank file %s holds an entry that is not "
                             "an item object" % path)
    return data


def save_bank(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=1)
        f.write("\n")


def find_by_fingerprint(data, text_fingerprint):
    for item in data.get("items", []):
        stored = item.get("fingerprint")
        if stored is None and item.get("text"):
            # An entry banked without a fingerprint on record is still
            # in the bank: fingerprint its words now, or its words
            # could be banked a second time unnoticed.
            stored = fingerprint(item["text"])
        if stored == text_fingerprint:
            return item
    return None


def find_by_id(data, item_id):
    for item in data.get("items", []):
        if item.get("id") == item_id:
            return item
    return None


def describe_entry(item):
    """One bank entry in words, tolerant of entries banked by hand
    with a field missing."""
    return "'%s' (%s): %s" % (item.get("id", "no id"),
                              item.get("added", "no date"),
                              item.get("text", ""))


def add_item(path, item_id, text):
    if not normalize(text):
        return False, ("REFUSED: no words to bank - the text is empty "
                       "once case, spaces and punctuation are stripped")
    data = load_bank(path)
    text_fingerprint = fingerprint(text)
    clash = find_by_fingerprint(data, text_fingerprint)
    if clash is not None:
        return False, ("REFUSED: those words are already in the bank as "
                       + describe_entry(clash))
    clash = find_by_id(data, item_id)
    if clash is not None:
        return False, (f"REFUSED: id '{item_id}' is already in the bank "
                       f"({clash.get('added', 'no date')})"
                       f": {clash.get('text', '')}")
    entry = {"id": item_id, "text": " ".join(text.split()),
             "fingerprint": text_fingerprint, "added": date.today().isoformat()}
    data.setdefault("items", []).append(entry)
    save_bank(path, data)
    return True, f"BANKED '{item_id}': {entry['text']}"


def check_text(path, text):
    if not normalize(text):
        return False, ("REFUSED: no words to check - the text is empty "
                       "once case, spaces and punctuation are stripped")
    data = load_bank(path)
    clash = find_by_fingerprint(data, fingerprint(text))
    if clash is None:
        return True, "FRESH: never used in this bank"
    return False, "ALREADY USED as " + describe_entry(clash)


def list_lines(path):
    data = load_bank(path)
    items = data.get("items", [])
    lines = [f"{len(items)} item(s) in {os.path.basename(path)}"]
    for item in items:
        lines.append("  " + describe_entry(item))
    return lines


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if not args:
        print(__doc__)
        return 0
    cmd = args[0]
    try:
        if cmd == "add":
            if len(args) < 4:
                print("REFUSED: add needs <bankfile> <id> <text...>")
                return 1
            ok, message = add_item(args[1], args[2], " ".join(args[3:]))
            print(message)
            return 0 if ok else 1
        if cmd == "check":
            if len(args) < 3:
                print("REFUSED: check needs <bankfile> <text...>")
                return 1
            fresh, message = check_text(args[1], " ".join(args[2:]))
            print(message)
            return 0 if fresh else 1
        if cmd == "list":
            if len(args) < 2:
                print("REFUSED: list needs <bankfile>")
                return 1
            for line in list_lines(args[1]):
                print(line)
            return 0
    except (ValueError, OSError) as exc:
        print("REFUSED: %s" % exc)
        return 1
    print("unknown command")
    return 1


if __name__ == "__main__":
    sys.exit(main())
