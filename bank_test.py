#!/usr/bin/env python3
"""Tests for bank.py - the Never-Twice Bank.

Runs the real CLI against a throwaway bank file and asserts on exit
codes and output. Cases: fresh add passes, exact duplicate refused,
near-duplicate (different case/punctuation/spacing) refused, different
text passes, check on an empty bank behaves, check finds a used text,
list shows what was banked.
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BANK = os.path.join(HERE, "bank.py")


def run(*args):
    return subprocess.run([sys.executable, BANK, *args],
                          capture_output=True, text=True)


def main():
    passed = failed = 0

    def expect(name, cond, detail=""):
        nonlocal passed, failed
        if cond:
            passed += 1
            print(f"PASS {name}")
        else:
            failed += 1
            print(f"FAIL {name} {detail}")

    with tempfile.TemporaryDirectory() as tmp:
        bank = os.path.join(tmp, "quotes.json")

        # check on an empty (not yet created) bank: fresh, exit 0
        r = run("check", bank, "anything at all")
        expect("check empty bank is fresh", r.returncode == 0 and "FRESH" in r.stdout,
               r.stdout + r.stderr)

        # add a fresh item: passes, exit 0
        r = run("add", bank, "q1", "Stay curious, and keep building.")
        expect("add fresh passes", r.returncode == 0 and "BANKED" in r.stdout,
               r.stdout + r.stderr)

        # exact duplicate: refused, exit 1, names the original entry
        r = run("add", bank, "q2", "Stay curious, and keep building.")
        expect("exact duplicate refused",
               r.returncode == 1 and "REFUSED" in r.stdout and "q1" in r.stdout,
               r.stdout + r.stderr)

        # near-duplicate: different case, punctuation, spacing: refused
        r = run("add", bank, "q3", "STAY  CURIOUS and keep building!")
        expect("near-duplicate refused",
               r.returncode == 1 and "REFUSED" in r.stdout and "q1" in r.stdout,
               r.stdout + r.stderr)

        # different text: passes
        r = run("add", bank, "q4", "Measure twice, ship once.")
        expect("different text passes", r.returncode == 0 and "BANKED" in r.stdout,
               r.stdout + r.stderr)

        # check a used text (reworded disguise): already used, exit 1
        r = run("check", bank, "measure twice ship once")
        expect("check finds used text",
               r.returncode == 1 and "ALREADY USED" in r.stdout and "q4" in r.stdout,
               r.stdout + r.stderr)

        # check a fresh text: exit 0
        r = run("check", bank, "A brand new line nobody banked.")
        expect("check fresh text", r.returncode == 0 and "FRESH" in r.stdout,
               r.stdout + r.stderr)

        # duplicate id with different words: refused
        r = run("add", bank, "q1", "Completely different words here.")
        expect("duplicate id refused", r.returncode == 1 and "REFUSED" in r.stdout,
               r.stdout + r.stderr)

        # list shows exactly the two banked items
        r = run("list", bank)
        expect("list shows 2 items",
               r.returncode == 0 and "2 item(s)" in r.stdout
               and "Stay curious" in r.stdout and "Measure twice" in r.stdout,
               r.stdout + r.stderr)

        # the bank file is plain JSON with fingerprints on record
        data = json.load(open(bank))
        expect("storage shape",
               len(data["items"]) == 2
               and all(len(i["fingerprint"]) == 64 for i in data["items"]),
               json.dumps(data)[:200])

    print(f"{passed}/{passed + failed} passed")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
