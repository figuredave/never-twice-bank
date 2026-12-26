# NEVER-TWICE BANK — a content bank that refuses duplicates by record

*Technical name: Content deduplication registry (text fingerprinting).*

**The family — one system, every piece on its own page:**

- [The Jacket](https://github.com/figuredave/the-jacket-muse) — the whole system these pieces came from
- [Grid Judge](https://github.com/figuredave/grid-judge) — see the exact thumbnail tile phones serve, pass or fail, before you post
- [Proof Pack Builder](https://github.com/figuredave/proof-pack-builder) — packs the screenshot proof behind a claim, stamped with address and time
- [Profile Doctor](https://github.com/figuredave/profile-doctor) — reads your public profile pages with cold eyes and flags what a stranger can't see

![Never-Twice Bank](never-twice-bank.png)


## The law it comes from

Never the same quote twice. Never the same post twice.

Anyone who posts regularly has repeated themselves and not known it —
a quote that went up in March goes up again in October, word for word,
because nobody wrote it down. Memory is not a record. This bank is the
record: every line you bank is stored with a fingerprint of its words,
and the bank refuses anything whose fingerprint is already on file.

The fingerprint is not fooled by disguises. Capital letters, extra
spaces, and punctuation are stripped before the fingerprint is made,
so "Stay curious!" and "stay  curious" are the same item to this bank —
because to a reader, they are the same line.

## How to run it

You need Python 3. Nothing else.

```
python3 bank.py add my-quotes.json first-line "The door is open to anyone willing to do the work."
python3 bank.py check my-quotes.json "Some line I am thinking of posting."
python3 bank.py list my-quotes.json
```

- **add** — bank an item under an id of your choosing. If the words
  (in any disguise) or the id are already banked, the bank refuses and
  tells you which entry they collide with. Exit code 1 on a refusal.
- **check** — ask before you post. Exit code 0 means FRESH, never
  used. Exit code 1 means ALREADY USED, and the bank prints the
  original entry so you can see when it went in.
- **list** — everything in the bank, oldest first.

Each bank is one plain JSON file, created by the first add. Use a
different file per collection — one for quotes, one for posts, one for
anything you must never repeat.

## What it does NOT do

- It does not judge whether two lines mean the same thing in different
  words. A true rewrite — same idea, genuinely new words — is a new
  item, and the bank treats it as one. The bank guards the words, not
  the meaning.
- It does not edit or delete entries. What is banked stays banked;
  that is what makes the record trustworthy.
- It does not post anything, anywhere. It keeps the record; you do
  the posting.
- It does not share or sync banks between people or machines. One
  file, one bank, on purpose.
