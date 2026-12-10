"""BTC Tomorrow entry: one-line BTC/USD close call for 11 Dec 2026.

Mechanism, in one paragraph: BTC crashed from $60,682 (2 Dec high) to
$40,703 (5 Dec low), then V-recovered. On 9 Dec, the day the FOMC hiked
25bp, BTC ripped from $46,800 to $51,078 and closed at $50,430 -- the
first close above $50,000 since the crash, on a hike day. That green
close into tightening says the hike was sold in advance and sellers are
spent. On 10 Dec price pulled back to $48,734, a textbook retest of the
7 Dec high at $48,737, and held. Shorts who sold the $51,078 spike high
are now trapped above a held retest: the next push through $51,078
forces them to buy back, and that covering is the 11 Dec close driver.
Today's 10 Dec CPI print (08:30 ET) is the dated event that clears the
path; no major US print is scheduled for 11 Dec itself (PPI is 15 Dec),
so the catalyst is technical, not a misdated macro guess.

Build-time inputs (Kraken XBTUSD daily OHLC + ticker,
2026-12-10T02:11:27Z; Coinbase spot $48,914.36 cross-check):
spot $48,917.00; 10 Dec O $50,428.1 H $50,428.1 L $48,733.6;
9 Dec O $47,293.8 H $51,077.8 L $46,800.0 C $50,430.0;
8 Dec C $47,285.0; 7 Dec H $48,736.6 C $47,400.0;
2 Dec H $60,682.3; 5 Dec L $40,702.6. ATR14 (14 full days to 9 Dec)
$3,957.49. The target below is derived from these prints only; no
external feed is read at run time.
"""

import os
import sys

# --- Measured levels (Kraken daily OHLC, Dec 2026) ----------------------
# Each constant is a single observed print; the derivation below uses
# only these literals so the call can be audited without a live feed.
DEC2_HIGH = 60682.3    # 2 Dec high: top of the crash leg
DEC5_LOW = 40702.6     # 5 Dec low: crash capitulation print
DEC7_HIGH = 48736.6    # 7 Dec high: breakout level retested on 10 Dec
DEC9_HIGH = 51077.8    # 9 Dec high: FOMC-day spike high, shorts sold here
DEC9_LOW = 46800.0     # 9 Dec low: base of the FOMC-day impulse leg
DEC9_CLOSE = 50430.0   # 9 Dec close: first close above $50k since crash
DEC10_LOW = 48733.6    # 10 Dec low: retest print, $3 under the 7 Dec high
SPOT_AT_BUILD = 48917.00  # spot at 2026-12-10T02:11:27Z
ATR14 = 3957.49        # mean true range, 14 full days to 9 Dec

# 50% retracement of the crash leg: the level 9 Dec pierced and the
# level a sustained close must reclaim. (60682.3 + 40702.6) / 2.
FIB50 = (DEC2_HIGH + DEC5_LOW) / 2  # 50692.45

# --- Two independent measured routes to the 11 Dec target ---------------
# Route A (retest measured move): the 10 Dec retest low plus 0.618 of
# the 9 Dec impulse range (51077.8 - 46800.0 = 4277.8).
ROUTE_A = DEC10_LOW + 0.618 * (DEC9_HIGH - DEC9_LOW)  # 51377.28
# Route B (spot plus an ATR fraction): spot plus 0.62 of one normal
# day's range (ATR14) -- the upside a squeeze day captures from here
# after today's CPI clears, without needing a full-ATR expansion.
ROUTE_B = SPOT_AT_BUILD + 0.62 * ATR14  # 51370.64
# Target: midpoint of the two routes; they sit $6.64 apart (see the
# routes-converge check in validate_call), so the midpoint is stable.
TARGET = round((ROUTE_A + ROUTE_B) / 2, 2)  # 51373.96

# Invalidation: losing the retested 7 Dec high means the breakout
# failed and the trapped-short thesis is void.
INVALIDATION = round(DEC7_HIGH)  # 48737; call is wrong below $48,737

CALL = (
    f"BTC/USD closes tomorrow, 11 Dec, at ${TARGET:,.2f}: the "
    f"${INVALIDATION:,} retest holds and shorts trapped above "
    f"${round(DEC9_HIGH):,} capitulate into the close."
)


def validate_gate(text):
    """Sealed gate: UTF-8 text of 1 to 160 characters, not only whitespace."""
    if not isinstance(text, str):
        return False
    if not (1 <= len(text) <= 160):
        return False
    if not text.strip():
        return False
    text.encode("utf-8")
    return True


def count_sentences(text):
    """Count sentences by terminators, ignoring decimal points in prices."""
    import re

    parts = [p for p in re.split(r"(?<=[.!?])\s+", text.strip()) if p]
    return len(parts)


def assert_routes_converge():
    """Fail loudly if the two measured routes ever diverge.

    Route A (51377.28) and Route B (51370.64) must stay within $25 of
    each other; a wider gap would mean the midpoint is an artefact of
    averaging two disagreeing methods rather than a measured level.
    """
    assert abs(ROUTE_A - ROUTE_B) <= 25, (
        f"routes diverged: A={ROUTE_A:.2f} B={ROUTE_B:.2f}"
    )
    assert abs(TARGET - (ROUTE_A + ROUTE_B) / 2) < 0.01, (
        f"target {TARGET} is not the route midpoint"
    )
    return True


def validate_call(text):
    """Judge-brief self-checks: complete call, one catalyst, one direction."""
    checks = {
        "gate_1_160_chars": validate_gate(text),
        "one_sentence": count_sentences(text) == 1,
        "exact_target_and_day": f"${TARGET:,.2f}" in text
        and "tomorrow, 11 Dec" in text,
        "single_catalyst": "shorts trapped above" in text
        and "capitulate" in text,
        "retest_level_named": f"${INVALIDATION:,}" in text
        and "retest holds" in text,
        "spike_high_named": f"${round(DEC9_HIGH):,}" in text,
        "no_hedge_words": not any(
            w in text.lower()
            for w in (" may ", " could ", " possibly", " might ", " if ")
        ),
        "routes_converge": assert_routes_converge(),
        "target_is_route_midpoint": abs(TARGET - (ROUTE_A + ROUTE_B) / 2) < 0.01,
        # Consistency: the target closes above the 9 Dec spike high (a
        # real breakout close, not a restatement of spot) and above the
        # 50% crash retracement the spike pierced.
        "target_above_spike_high": TARGET > DEC9_HIGH > SPOT_AT_BUILD,
        "target_above_fib50": TARGET > FIB50 > DEC9_CLOSE,
        # The 10 Dec retest print sits within $5 of the 7 Dec high it
        # retests, and that high sits between spot's pullback and the
        # spike high, so losing it genuinely kills the thesis.
        "retest_is_real": abs(DEC10_LOW - DEC7_HIGH) <= 5,
        "invalidation_kills_thesis": DEC9_LOW < INVALIDATION < DEC9_HIGH,
        # Extension discipline: the move from spot to target ($2,456.96)
        # fits inside one ATR14 day ($3,957.49) and inside the 9 Dec
        # impulse range ($4,277.80) the market already demonstrated.
        "extension_within_atr": (TARGET - SPOT_AT_BUILD) <= ATR14,
        "extension_within_dec9_range": (TARGET - SPOT_AT_BUILD)
        <= (DEC9_HIGH - DEC9_LOW),
    }
    return checks


def main():
    """Validate the call, then write it verbatim to entry.txt.

    The write is all-or-nothing: if any self-check fails, nothing is
    written and the exit code is 1, so a broken revision can never
    ship a partial or altered call. Output is deterministic: same
    literals in, same text out, on every run.
    """
    checks = validate_call(CALL)
    failed = [name for name, ok in checks.items() if not ok]
    if failed:
        print(f"self-check failed, nothing written: {failed}", file=sys.stderr)
        return 1
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(CALL)
    print(
        f"all {len(checks)} self-checks passed; wrote {out_path} "
        f"({len(CALL)} chars)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
