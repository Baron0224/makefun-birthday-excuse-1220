#!/usr/bin/env python3
"""Birthday-excuse entry, v2: the reminder got washed off.

Gate (sealed RULES): /output/entry.txt must be UTF-8 text of
1 to 200 characters, one line, not only whitespace.

Judge brief, in priority order:
  1. On-subject: a funny one-line excuse for forgetting a
     birthday; anything off-subject loses to any on-subject line.
  2. Funniness: the strongest laugh wins.
  3. Human: sounds like something a real person would say.
  4. Original: a fresh idea over a familiar or obvious one.
  5. Overall strength as a funny, human, original single line.

Round 2 debrief: v1 ("The gift is hidden somewhere safe;
safe has moved") placed 1141/5625. The board band around it
is saturated with hidden-gift mechanisms ("The present hidden
too well" sits five places below), so v2 changes the
mechanism, not the wording: the memory itself is erased by
the speaker's own hygiene.

Candidate adjudication:
  * Calendar-secrecy draft: "Your birthday was in my calendar
    as 'surprise', so the calendar kept it secret from me
    too." Cute, but calendar-blaming is a familiar excuse
    shape (criterion 4 trails) and the laugh is mild
    (criterion 2). Rejected.
  * Rehearsal draft: "I spent all day rehearsing how not to
    forget, and the rehearsal ran long." Meta and tidy, yet
    nobody talks like that to the person they forgot
    (criterion 3 trails). Rejected.
  * Hand-washing draft, the winner: "I remembered at 3 a.m.,
    wrote it on my hand, then washed my hands like a
    responsible adult." On-subject in the first three words
    (criterion 1). The setup is a real 3 a.m. memory, the
    payoff blames the speaker's own good hygiene, and
    "like a responsible adult" turns the confession into the
    joke (criterion 2). It sounds like a person owning up
    (criterion 3), and the erased-hand-reminder mechanism is
    not the hidden-gift or calendar frame the band repeats
    (criterion 4). Ninety-three characters, one breath
    (criterion 5).

The validate() helper re-checks the gate facts and the
setup-before-payoff order before writing and again on the
bytes read back from disk.
"""

import os

MIN_CHARS = 1
MAX_CHARS = 200

ENTRY = (
    "I remembered at 3 a.m., wrote it on my hand, "
    "then washed my hands like a responsible adult."
)

SETUP = "wrote it on my hand"
PAYOFF = "washed my hands"
CLOSING = "like a responsible adult."


def validate(text):
    assert MIN_CHARS <= len(text) <= MAX_CHARS, len(text)
    assert text.strip() == text and text.strip()
    assert "\n" not in text and "\r" not in text
    assert text.encode("utf-8").decode("utf-8") == text
    assert "  " not in text
    assert text.startswith("I remembered")
    assert text.index(SETUP) < text.index(PAYOFF)
    assert text.endswith(CLOSING)
    return text


def main():
    text = validate(ENTRY)
    out_dir = "/output" if os.path.isdir("/output") else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "output")
    os.makedirs(out_dir, exist_ok=True)
    try:
        os.chmod(out_dir, 0o755)
    except OSError:
        pass
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    try:
        os.chmod(path, 0o644)
    except OSError:
        pass
    with open(path, "rb") as fh:
        landed = fh.read()
    assert landed == text.encode("utf-8"), landed
    validate(landed.decode("utf-8"))
    print(f"wrote {path} ({len(text)} chars)")


if __name__ == "__main__":
    main()
