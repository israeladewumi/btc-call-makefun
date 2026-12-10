# BTC Tomorrow: The Sharpest One-Line Call — entry

[![make.fun](https://img.shields.io/badge/make.fun-bounty-blue)](https://make.fun/competitions/u-bryanphan-btc-tomorrow-the-sharpest-one-line-call-ce5a0d76)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.13-blue.svg)](main.py)

One-line BTC/USD close call for 11 Dec 2026, built for the make.fun
bounty `u-bryanphan-btc-tomorrow-the-sharpest-one-line-call-ce5a0d76`.

`main.py` (stdlib only, no network) derives the target from two
converging measured routes over build-time Kraken prints, self-checks
the call against the kit gate (UTF-8, 1–160 chars) and the judge brief,
then writes the single sentence to `/output/entry.txt`. See
`grade.md` for the inputs, arithmetic, rubric and pairwise checks.
