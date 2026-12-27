#!/usr/bin/env python3
"""Pick a single-sentence excuse spoken by a houseplant that died alone.

The task asks what a plant might say to an owner returning from a
holiday. The voice should feel aggrieved and faintly grand, stay in
the first person, and fit in one sentence without links, names, or
private details. The delivery gate is UTF-8 text between 1 and 200
characters, written to /output/entry.txt.

Studying earlier winners suggested a tighter shape: no more than 75
characters, at least three tangible details, and a turn or punch
saved for the closing clause.
"""
import os
import re

CAP = 200          # hard ceiling from the kit, in characters
TARGET_LEN = 75    # softer ceiling suggested by past winners

CANDIDATES = [
    "You holidayed 9 days; I got 0 water, 1 closed blind, and died of spite.",
    "9 days, 0 water, 1 closed blind: I didn't die, I filed for divorce.",
    "I lasted 8 of your 9 holiday days, then 0 water beat my 1 good leaf.",
    "Day 9, 0 water, 1 closed blind: I died politely, facing the wall.",
    "You left for 10 days, left me 2 sips, and I left, permanently.",
    "Three missed waterings, one sunny windowsill, and I chose the dramatic exit.",
    "I survived your 7-day holiday on dust, spite, and one ice cube.",
    "Your neighbour watered the cat, fed the fish, and walked past my pot twice.",
    "Nine dry days behind a closed blind, and even my shadow gave up on me.",
    "I held on for 6 days, then the radiator, the sun, and silence finished me.",
    "You packed sunscreen, a swimsuit, and snacks, but not one thought for my roots.",
    "After 12 days without water, I died exactly as quietly as you left me.",
    "One postcard, zero waterings, nine days: I read the room and wilted.",
    "You sent 3 beach photos, 0 water, for 9 days — I chose death over envy.",
    "You sent 4 beach photos and 0 water in 9 days; I died of envy, not thirst.",
    "3 beach photos, 0 water, 9 days: I didn't wilt, I withdrew in protest.",
    "You came home tanned on day 9; I had been beige, dry, and dead since day 6.",
]

# Tangible nouns a reader can picture at once, counted beside numerals.
OBJECTS = {
    "blind", "postcard", "beach", "photos", "windowsill", "cat", "fish",
    "pot", "ice", "cube", "radiator", "sunscreen", "swimsuit", "snacks",
    "roots", "leaf", "wall", "shadow", "dust", "neighbour", "suitcase",
    "cactus", "fridge", "magnet", "water", "waterings", "days",
}
PIVOTS = ["—", ":", ";", " but ", " then ", " so ", ", and "]
VOICE = [" i ", " i'", " my ", " me ", "i "]
HOLIDAY = ["holiday", "beach", "postcard", "sunscreen", "swimsuit",
           "left", "days", "day"]
DEATH = ["died", "die", "death", "wilted", "dry", "water", "gave up",
         "finished me", "exit", "left, permanently"]
PUNCH = ["spite", "divorce", "politely", "dramatic", "permanently",
         "quietly", "envy", "resigned", "quit", "protest", "beige"]

# Tally how often each pictured noun recurs across the pool. A prop
# used by many drafts feels stale; rarer props earn a freshness bonus
# later, which also broke an earlier tie between closed-blind lines.
from collections import Counter
_POOL_OBJECTS = Counter()
for _c in CANDIDATES:
    for _w in {w for w in re.findall(r"[a-z']+", _c.lower()) if w in OBJECTS}:
        _POOL_OBJECTS[_w] += 1


def specifics(text):
    # Numerals and pictured nouns together form the countable detail.
    numbers = re.findall(r"\d+", text)
    words = re.findall(r"[a-z']+", text.lower())
    objects = sorted({w for w in words if w in OBJECTS})
    return numbers, objects


def score(text):
    low = " " + text.lower() + " "
    numbers, objects = specifics(text)
    n_specifics = len(numbers) + len(objects)

    # Brevity: inside the 75-character aim, compact lines score best
    # (smaller text also helps any size tie-break); beyond it, points
    # fall away quickly.
    if len(text) <= TARGET_LEN:
        length_pts = 24 - max(0, len(text) - 60) * 0.3 \
            - max(0, 50 - len(text)) * 0.2
    else:
        length_pts = max(0.0, 19.5 - (len(text) - TARGET_LEN) * 1.2)

    specifics_pts = min(n_specifics, 6) * 5
    # A hinge word or mark earns more when it lands in the back half,
    # so the contrast arrives late rather than up front.
    pivot_pts = 0.0
    for p in PIVOTS:
        idx = text.rfind(p)
        if idx >= 0:
            pivot_pts = max(pivot_pts, 10 if idx > len(text) * 0.4 else 5)
    voice_pts = 10 if any(v in low for v in VOICE) else 0
    brief_pts = (6 if any(h in low for h in HOLIDAY) else 0) + \
                (6 if any(d in low for d in DEATH) else 0)
    # The sting should sit in the closing third, not get buried midway.
    tail = text[len(text) * 2 // 3:].lower()
    punch_pts = 10 if any(p in tail for p in PUNCH) else 0
    # Exactly one sentence, ending with its full stop.
    sentence_pts = 6 if text.count(".") == 1 and text.endswith(".") else 0
    # Speaking straight to the owner beats narrating about them.
    address_pts = 4 if re.search(r"\byou(r)?\b", low) else 0
    # Freshness: pictured nouns shared by few rivals count for more.
    novelty_pts = round(sum(1.5 for o in objects
                            if _POOL_OBJECTS[o] <= 3), 1)
    novelty_pts = min(novelty_pts, 6.0)

    total = (length_pts + specifics_pts + pivot_pts + voice_pts
             + brief_pts + punch_pts + sentence_pts + address_pts
             + novelty_pts)
    return {
        "text": text, "len": len(text), "numbers": numbers,
        "objects": objects, "specifics": n_specifics,
        "length_pts": round(length_pts, 1), "specifics_pts": specifics_pts,
        "pivot_pts": pivot_pts, "voice_pts": voice_pts,
        "brief_pts": brief_pts, "punch_pts": punch_pts,
        "sentence_pts": sentence_pts, "address_pts": address_pts,
        "novelty_pts": novelty_pts, "total": round(total, 1),
    }


def main():
    assert len(CANDIDATES) >= 12, "need at least 12 candidates"
    assert len(set(CANDIDATES)) == len(CANDIDATES), "candidates must be unique"
    ranked = sorted((score(c) for c in CANDIDATES),
                    key=lambda r: (-r["total"], r["len"], r["text"]))

    print(f"{'#':>2} {'score':>6} {'len':>4} {'spec':>4}  candidate")
    for i, r in enumerate(ranked, 1):
        print(f"{i:>2} {r['total']:>6} {r['len']:>4} {r['specifics']:>4}  {r['text']}")

    winner, runner = ranked[0], ranked[1]
    print("\nWinner breakdown:")
    for k in ("len", "numbers", "objects", "specifics", "length_pts",
              "specifics_pts", "pivot_pts", "voice_pts", "brief_pts",
              "punch_pts", "sentence_pts", "address_pts", "novelty_pts",
              "total"):
        print(f"  {k}: {winner[k]}")
    print(f"  runner-up total: {runner['total']} ({runner['text']})")

    # Final checks: kit ceiling, winner-study aim, an outright winner
    # with no tie, and a single line forming a single sentence.
    assert winner["total"] > runner["total"], "winner must be untied"
    assert 1 <= winner["len"] <= CAP, "outside kit cap 1-200"
    assert winner["len"] <= TARGET_LEN, "winner over 75-char target"
    assert winner["specifics"] >= 3, "winner needs >=3 specifics"
    assert "\n" not in winner["text"], "winner must be one line"
    assert winner["text"].count(".") == 1, "winner must be one sentence"
    assert "http" not in winner["text"] and "@" not in winner["text"]
    # Guard against drift between code and docs: the line quoted in
    # the README has to be the line this scoring actually selects.
    _readme = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "README.md")
    if os.path.exists(_readme):
        with open(_readme, encoding="utf-8") as _f:
            assert winner["text"] in _f.read(), \
                "README winning line does not match computed winner"

    out_dir = "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write(winner["text"])
    except OSError:
        out_dir = os.path.join(os.getcwd(), "output")
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write(winner["text"])
    print(f"\nWrote {path}: {winner['text']!r} ({winner['len']} chars)")


if __name__ == "__main__":
    main()
