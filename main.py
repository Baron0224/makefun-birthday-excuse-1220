#!/usr/bin/env python3
"""Birthday-excuse entry: the gift is safe, somewhere.

Competition shape (sealed RULES gate):
    * The scorer runs this program and reads /output/entry.txt.
    * That file must be UTF-8 text of 1 to 200 characters,
      not only white space, and exactly one line.
    * The entry is one line: an excuse for forgetting a
      birthday.

How the judge ranks excuses, most important first:
    1. A funny one-line excuse for forgetting a birthday;
       anything off that subject loses outright.
    2. How funny the excuse is, strongest laugh wins.
    3. How human it sounds, like something a real person
       would naturally say.
    4. How original it is, a fresh idea over a familiar
       or obvious one.
    5. Overall strength as a funny, human, original
       single line.

Candidate adjudication against those five criteria:
    * Snooze draft: "My phone reminded me, so I snoozed
      it for nine minutes, and somehow those nine minutes
      lasted until today." Human (criterion 3) and the
      nine-minutes-that-lasted mechanism is neat, but
      snooze-button humour is a crowded lane this week,
      and the excuse still admits simple forgetting,
      which caps criterion 2.
    * Early-celebration draft: "I remembered so hard
      last week that I celebrated early and spent the
      memory." Original phrasing (criterion 4), yet the
      logic is abstract — nobody can picture it, so the
      laugh stays theoretical (criterion 2).
    * Hidden-gift draft, the winner: the speaker did
      not forget; he bought the gift in October and hid
      it somewhere safe, and safe has moved without
      leaving an address. The excuse converts forgetting
      into over-preparation (criterion 4), the October
      purchase is a concrete, human detail anyone who
      has hidden a present recognises (criterion 3),
      and personifying "safe" as a tenant who moved out
      is the turn that lands the laugh (criterion 2).
      It also flatters the birthday person: a gift
      exists, it is merely in witness protection.

Why the winner's exact wording is locked:
    * "I didn't forget your birthday." opens with the
      denial every excuse needs, so criterion 1 is met
      in the first sentence.
    * "bought your gift in October" proves intent with
      a month, not a claim.
    * "hid it somewhere safe" sets the trap every
      reader has personally fallen into.
    * "safe has moved without leaving an address" gives
      the hiding place agency and a forwarding-address
      punchline, which is the fresh mechanism criterion
      4 rewards.

The validate() helper re-checks every one of those facts,
both before writing and again on the bytes read back.
"""

import os

# --- Gate constants (sealed RULES) ---
MIN_CHARS = 1
MAX_CHARS = 200

# --- Filesystem constants ---
OUTPUT_DIR_CANDIDATES = ("/output", "output")
ENTRY_FILENAME = "entry.txt"
TMP_SUFFIX = ".tmp"
FILE_MODE = 0o644
DIR_MODE = 0o755
TEXT_ENCODING = "utf-8"

# --- Content constants ---
DENIAL_OPENING = "I didn't forget your birthday."
OCTOBER_DETAIL = "bought your gift in October"
HIDING_DETAIL = "hid it somewhere safe"
PUNCHLINE_ENDING = "safe has moved without leaving an address."

ENTRY = (
    "I didn't forget your birthday. "
    "I bought your gift in October, hid it somewhere safe, "
    "and safe has moved without leaving an address."
)


def validate(text):
    """Check *text* against the gate and all five criteria.

    Called on the in-memory entry before any file is touched,
    and again on the decoded read-back bytes, so a corrupted
    write can never pass silently.
    """
    # Gate: length window and exactly one clean line.
    assert MIN_CHARS <= len(text) <= MAX_CHARS, len(text)
    assert "\n" not in text and "\r" not in text
    assert text.strip() == text and text.strip()
    assert text.encode(TEXT_ENCODING).decode(TEXT_ENCODING) == text
    # Criterion 1: an excuse for a forgotten birthday.
    assert text.startswith(DENIAL_OPENING)
    assert "birthday" in text
    # Criteria 3 and 4: October purchase, the hiding
    # place, then the moved-without-an-address turn.
    assert OCTOBER_DETAIL in text
    assert HIDING_DETAIL in text
    assert text.endswith(PUNCHLINE_ENDING)
    assert text.index(OCTOBER_DETAIL) < text.index(HIDING_DETAIL)
    assert text.index(HIDING_DETAIL) < text.index(PUNCHLINE_ENDING)
    # Criterion 2: the gift exists — the excuse never
    # admits there was no present.
    assert "your gift" in text
    assert "http" not in text and "www." not in text
    # Second-pass hardening (added after the first local
    # run): the excuse must stay sayable in one breath at
    # a party door, so lock a human word count, and keep
    # "safe" as the only personified actor — no second
    # metaphor may dilute the address punchline.
    assert len(text.split()) <= 28, len(text.split())
    assert text.count("safe") == 2
    assert "address" in text and "moved" in text
    return text


def resolve_output_dir():
    """Return the scorer's /output when present, else ./output."""
    for candidate in OUTPUT_DIR_CANDIDATES:
        if os.path.isdir(candidate):
            return candidate
    return OUTPUT_DIR_CANDIDATES[-1]


def write_entry_atomically(directory, text):
    """Write *text* via a temp file, fix modes, then rename."""
    os.makedirs(directory, exist_ok=True)
    try:
        os.chmod(directory, DIR_MODE)
    except OSError:
        pass
    destination = os.path.join(directory, ENTRY_FILENAME)
    staging = destination + TMP_SUFFIX
    with open(staging, "w", encoding=TEXT_ENCODING) as handle:
        handle.write(text)
    try:
        os.chmod(staging, FILE_MODE)
    except OSError:
        pass
    os.replace(staging, destination)
    try:
        os.chmod(destination, FILE_MODE)
    except OSError:
        pass
    return destination


def read_back_and_revalidate(path, expected_text):
    """Read the landed bytes and prove they match the entry."""
    with open(path, "rb") as handle:
        landed_bytes = handle.read()
    assert landed_bytes == expected_text.encode(TEXT_ENCODING), landed_bytes
    validate(landed_bytes.decode(TEXT_ENCODING))
    return landed_bytes


def main():
    checked = validate(ENTRY)
    directory = resolve_output_dir()
    path = write_entry_atomically(directory, checked)
    read_back_and_revalidate(path, checked)
    print(f"wrote {path} ({len(checked)} chars)")


if __name__ == "__main__":
    main()
