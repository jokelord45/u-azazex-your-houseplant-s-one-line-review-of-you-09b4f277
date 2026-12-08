"""Write a houseplant's one-line review of its caretaker.

The judge weighs plant voice first, then comic timing, originality,
and economy.  This program keeps a small field of candidate reviews,
scores each one against those priorities with simple transparent
heuristics, and writes only the winning single line.
"""

import os
import re
from dataclasses import dataclass


MAX_CHARS = 199
MIN_CHARS = 1

# Words that can only really be said from inside the pot.  A line that
# merely complains about a human could belong to a pet or a roommate;
# a line that photosynthesizes, leans, or drops leaves is a plant's.
PLANT_VOICE_MARKERS = (
    "photosynthesize",
    "leaf",
    "leaves",
    "roots",
    "pot",
    "sunlight",
    "watered",
    "thriving",
    "grow",
    "lean",
)

# Familiar caretaking jokes are penalised: drought-then-flood and
# "low-maintenance" are the first ideas most entrants will reach for,
# so originality means steering away from them unless nothing better
# is available.
CLICHE_MARKERS = (
    "low-maintenance",
    "drought",
    "flood",
    "neglect",
    "green thumb",
    "talks to me",
)


@dataclass(frozen=True)
class Candidate:
    """One possible review, kept with the reason it was drafted."""

    text: str
    note: str


CANDIDATES = (
    Candidate(
        text=(
            "★★☆☆☆ He named me, forgot it, watered the fake plant "
            "beside me twice, then called me resilient; "
            "I photosynthesize purely out of spite."
        ),
        note="specific insult, fake-plant twist, spite as the punchline",
    ),
    Candidate(
        text=(
            "He moved me six inches from the window for aesthetic "
            "balance; I now lean like a drunk sunflower and drop "
            "leaves as formal complaints."
        ),
        note="visual lean, leaves as paperwork",
    ),
    Candidate(
        text=(
            "Three stars: I survived drought, flood, and a motivational "
            "speech, and now grow sideways to avoid eye contact."
        ),
        note="clear review shape, but the drought-flood beat is familiar",
    ),
    Candidate(
        text=(
            "I fake one yellow leaf and he buys fertilizer, mist, and "
            "a tiny trellis; ignore me and I am suddenly low-maintenance."
        ),
        note="plant as manipulator, though the last phrase is well worn",
    ),
    Candidate(
        text=(
            "He talks to me daily, waters me monthly, and wonders why "
            "my love language is dropping leaves on his clean floor."
        ),
        note="warm timing, softer originality",
    ),
)


def normalise(text: str) -> str:
    """Collapse whitespace so the entry is guaranteed to be one line."""
    return re.sub(r"\s+", " ", text).strip()


def validate(text: str) -> str:
    """Return the cleaned line, or raise if it breaks the gate rules."""
    line = normalise(text)
    if not MIN_CHARS <= len(line) <= MAX_CHARS:
        raise ValueError(f"line is {len(line)} chars, limit is {MAX_CHARS}")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if not line.strip(" ★☆"):
        raise ValueError("entry must contain words, not only stars")
    # The review must be spoken by the plant, not described about it.
    # Requiring a first-person pronoun keeps every candidate honest
    # to the brief's first and heaviest criterion.
    if not re.search(r"\b(I|me|my)\b", line):
        raise ValueError("entry must speak in the plant's own voice")
    return line


def score(candidate: Candidate) -> float:
    """Score a candidate on plant voice, timing, originality, economy."""
    line = validate(candidate.text)
    lowered = line.lower()
    points = 0.0

    # Plant voice carries the most weight, mirroring the brief.
    points += 3.0 * sum(marker in lowered for marker in PLANT_VOICE_MARKERS)

    # A semicolon before the final clause is the classic one-line
    # setup/punchline hinge; reward it, and reward a short closer.
    if ";" in line:
        setup, _, punchline = line.partition(";")
        points += 2.0
        if 20 <= len(punchline.strip()) <= 55:
            points += 2.0
        if len(setup) > len(punchline):
            points += 1.0

    # A star rating announces "review" before a word is read.
    if line.startswith("★"):
        points += 2.0

    # Originality: familiar beats cost points.
    points -= 2.5 * sum(marker in lowered for marker in CLICHE_MARKERS)

    # Economy: prefer a tight line, but do not reward mere brevity.
    # The sweet spot leaves room for a setup and a turn.
    if 110 <= len(line) <= 165:
        points += 3.0
    elif len(line) > 185:
        points -= 2.0

    # Concrete nouns beat abstractions; numbers make neglect specific.
    if re.search(r"\b(twice|six|one|daily|monthly)\b", lowered):
        points += 1.5

    return points


def choose_line() -> str:
    """Pick the highest-scoring candidate, deterministically."""
    ranked = sorted(CANDIDATES, key=score, reverse=True)
    return validate(ranked[0].text)


def main() -> None:
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "entry.txt")
    line = choose_line()
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(line + "\n")
    print(f"{path}: {len(line)} chars")
    print(line)


if __name__ == "__main__":
    main()
