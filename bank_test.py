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
        result = run("check", bank, "anything at all")
        expect("check empty bank is fresh", result.returncode == 0 and "FRESH" in result.stdout,
               result.stdout + result.stderr)

        # add a fresh item: passes, exit 0
        result = run("add", bank, "q1", "Stay curious, and keep building.")
        expect("add fresh passes", result.returncode == 0 and "BANKED" in result.stdout,
               result.stdout + result.stderr)

        # exact duplicate: refused, exit 1, names the original entry
        result = run("add", bank, "q2", "Stay curious, and keep building.")
        expect("exact duplicate refused",
               result.returncode == 1 and "REFUSED" in result.stdout and "q1" in result.stdout,
               result.stdout + result.stderr)

        # near-duplicate: different case, punctuation, spacing: refused
        result = run("add", bank, "q3", "STAY  CURIOUS and keep building!")
        expect("near-duplicate refused",
               result.returncode == 1 and "REFUSED" in result.stdout and "q1" in result.stdout,
               result.stdout + result.stderr)

        # different text: passes
        result = run("add", bank, "q4", "Measure twice, ship once.")
        expect("different text passes", result.returncode == 0 and "BANKED" in result.stdout,
               result.stdout + result.stderr)

        # check a used text (reworded disguise): already used, exit 1
        result = run("check", bank, "measure twice ship once")
        expect("check finds used text",
               result.returncode == 1 and "ALREADY USED" in result.stdout and "q4" in result.stdout,
               result.stdout + result.stderr)

        # check a fresh text: exit 0
        result = run("check", bank, "A brand new line nobody banked.")
        expect("check fresh text", result.returncode == 0 and "FRESH" in result.stdout,
               result.stdout + result.stderr)

        # duplicate id with different words: refused
        result = run("add", bank, "q1", "Completely different words here.")
        expect("duplicate id refused", result.returncode == 1 and "REFUSED" in result.stdout,
               result.stdout + result.stderr)

        # list shows exactly the two banked items
        result = run("list", bank)
        expect("list shows 2 items",
               result.returncode == 0 and "2 item(s)" in result.stdout
               and "Stay curious" in result.stdout and "Measure twice" in result.stdout,
               result.stdout + result.stderr)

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
