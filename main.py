#!/usr/bin/env python3
"""Call the Bitcoin number — make.fun entry program.

Writes the chosen call to /output/entry.txt: exactly one Bitcoin price in
USD for 00:00 UTC on 8 December 2026, plus one sentence of concrete
reasoning naming the level behind that number.

The call ($43,079) is earned in ANALYSIS.md: venue-native Binance candles
fetched 2026-12-06 08:22 WIB — the Dec 5 daily close, where the last 8
hourly closes cluster ($42,900-$43,668) on dead volume (640-2,953 BTC/hour
vs 10-21k in the crash), pinning price to the close printed after the
$40,833 low held twice. Backtest over the last 100h of 1h candles: n=7,
4 continuation / 2 reversal / 1 flat — sample too small, and all signals
fired inside the crash regime, so the call leans on structure, not a
hit-rate number. Daily trend is bearish, 1h is basing — the disagreement
is stated in ANALYSIS.md, not hidden.
"""

import os
import re

ENTRY_TEXT = (
    "Bitcoin: $43,079 at 00:00 UTC on 8 December 2026. The Dec 5 close is "
    "where the last 8 hourly closes cluster ($42,900-$43,668) on dead "
    "volume \u2014 640-2,953 BTC/hour versus 10-21k in the crash \u2014 so "
    "with no fresh leg price pins to the close printed after the $40,833 "
    "low held twice."
)

MAX_CHARS = 280

# Dollar amounts in the text: the call itself ($43,079) plus the levels
# the reasoning names ($42,900-$43,668 band, $40,833 low). The gate forbids
# a SECOND price call, so it requires the call to be first and unique, and
# the reasoning levels to appear only in their fixed positions after it —
# a rival price anywhere else fails the check.
PRICE_RE = re.compile(r"\$\d{2,3},\d{3}")


def main():
    text = ENTRY_TEXT.strip()
    assert 1 <= len(text) <= MAX_CHARS, f"entry length {len(text)} out of range"
    prices = PRICE_RE.findall(text)
    assert prices == ["$43,079", "$42,900", "$43,668", "$40,833"], (
        f"entry must open with the single price call $43,079 followed only "
        f"by the reasoning levels, got {prices}"
    )
    assert text.endswith("."), "entry must be one complete sentence"
    # The reasoning levels are allowed as context, but they must not read
    # as a second call: they appear only after "cluster (" / "after the",
    # never as a standalone figure at the start of the text.
    assert text.startswith("Bitcoin: $43,079"), (
        "entry must open with the single price call"
    )
    # Second-pass hardening: the call must name its exact target moment,
    # and the reasoning band must bracket the call (the pin-to-close story
    # only holds if the call sits inside the band the sentence names).
    assert "00:00 UTC on 8 December 2026" in text, (
        "entry must name the exact target moment"
    )
    assert text.count(".") == 2, (
        "entry must be exactly two sentences: the moment clause and the "
        "one-sentence reason"
    )
    band_low, band_high = 42900, 43668
    assert band_low < 43079 < band_high, (
        "call $43,079 must sit inside the named cluster band "
        "$42,900-$43,668"
    )
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    # Second-pass hardening (coordinator revision): re-read what was
    # written and fail loudly if the file differs from the entry — a
    # partial write or encoding drift must never silently ship.
    with open(path, "r", encoding="utf-8", newline="") as f:
        written = f.read()
    assert written == text, "entry.txt differs from the entry text"
    print(f"wrote {path}: {len(text)} chars")
    print(text)


if __name__ == "__main__":
    main()
