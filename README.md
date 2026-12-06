# The Daily Ledger — Saturday 5 December 2026

[![make.fun bounty](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/akbare12/news-05dec-b796-ledger/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/akbare12/news-05dec-b796-ledger/reward.svg)](https://make.fun/bounty/news-image-20261205)

A 1024×1024 news edition for Saturday 5 December 2026: 24 stories, 13 pictured,
every item labelled CONFIRMED, REPORTED or CLAIM, with a KPI strip, a pinned
world map, an ALSO TODAY rail and a two-line DATE CHECK footer.

## Run

```sh
python3 main.py
```

`main.py` is standard-library only and copies the pre-rendered `entry.png`
into `$MAKEFUN_OUTPUT_DIR` (default `out/`). The artwork itself is rendered
at build time by `gen.py` (Pillow). Sources are wire reports; disputed
items stay labelled CLAIM rather than stated as fact.
