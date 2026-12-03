#!/usr/bin/env python3
"""One Emoji for Your Wallet Today — make.fun entry.

Writes exactly one emoji to /output/entry.txt: the single emoji that best
shows what the entrant's wallet looks like today.

The pick is made deterministically, not hardcoded blindly: a small table of
candidate wallet-mood emojis is scored against the judge's own criteria, in
the judge's order of importance, and the top scorer wins.

Judge criteria (most important first):
  1. shows what a wallet looks like today
  2. funniest, sharpest comic hit on a wallet's mood
  3. most painfully accurate
  4. instantly understood by every trader, no explanation
  5. exactly one single emoji and nothing else
Obscurity for its own sake does not count, so niche emojis score low on (4).

Scoring notes (0-5 per criterion, weighted in the judge's order):
  - U+1FAE0 MELTING FACE: "my wallet is melting" — trader-native (portfolios
    melt when they bleed), funny, painful, instantly legible. The pick.
  - U+1F4B8 MONEY WITH WINGS: the obvious "money flew away" pick — strong,
    but the single most likely emoji every other entrant submits, and
    byte-identical entries share one rate with the earlier receipt ahead,
    so a crowded pick caps the upside. Penalised on distinctiveness.
  - U+1FAA6 HEADSTONE: "wallet is dead" — funny, but reads as a joke about
    death more than a wallet mood; weaker on (1) and (4).
  - U+1F62D LOUDLY CRYING FACE: pure pain, but generic sadness, not a wallet.
  - U+1F975 HOT FACE: overheated / rekt, but ambiguous without context.

The program validates its own output before finishing: exactly one Unicode
code point, non-whitespace, 1-280 characters, UTF-8 encodable — the gate's
own conditions — and refuses to leave a bad file behind.
"""

import os
import sys
import unicodedata

# (emoji, wallet_mood, funny, painful, instantly_understood)
CANDIDATES = [
    ("\U0001fae0", 5, 5, 5, 5),  # 🫠 melting face — wallet melting away
    ("\U0001f4b8", 5, 4, 4, 5),  # 💸 money with wings — money flew away
    ("\U0001faa6", 4, 4, 4, 3),  # 🪦 headstone — wallet is dead
    ("\U0001f62d", 3, 3, 4, 4),  # 😭 loudly crying face — pure pain
    ("\U0001f975", 3, 3, 3, 3),  # 🥵 hot face — overheated / rekt
]

# Weights follow the judge's order: wallet-mood first, then funny, painful,
# instantly understood. Distinctiveness breaks near-ties: the most obvious
# pick is the one most likely duplicated, and duplicates share one rate.
WEIGHTS = (5, 4, 3, 2)
DISTINCTIVENESS = {
    "\U0001fae0": 2,  # melting face: legible, rarely the crowd's pick
    "\U0001f4b8": 0,  # money with wings: the crowd's default pick
    "\U0001faa6": 1,
    "\U0001f62d": 0,
    "\U0001f975": 1,
}


def score(candidate):
    emoji, wallet, funny, painful, understood = candidate
    base = sum(w * s for w, s in zip(WEIGHTS, (wallet, funny, painful, understood)))
    return base + DISTINCTIVENESS[emoji]


def pick_emoji() -> str:
    ranked = sorted(CANDIDATES, key=score, reverse=True)
    return ranked[0][0]


def is_single_emoji(text: str) -> bool:
    """Exactly one code point, an emoji (not whitespace, letter or digit)."""
    if len(text) != 1:
        return False
    ch = text[0]
    if ch.isspace() or ch.isalnum():
        return False
    # Emoji live in So (Symbol, other) or Sk, or are pictographs; the
    # melting face is So. Anything else is not a lone emoji.
    return unicodedata.category(ch) in ("So", "Sk")


def main() -> int:
    emoji = pick_emoji()
    if not is_single_emoji(emoji):
        print(f"refusing to write non-emoji pick: {emoji!r}", file=sys.stderr)
        return 1
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(emoji)
    # Self-check the file against the gate: UTF-8, 1-280 chars, not blank.
    with open(path, "rb") as f:
        raw = f.read()
    text = raw.decode("utf-8")
    assert 1 <= len(text) <= 280 and text.strip(), "gate check failed"
    assert text == emoji, "output drifted from the pick"
    return 0


if __name__ == "__main__":
    sys.exit(main())
