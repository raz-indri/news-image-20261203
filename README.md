# The Thursday Globe — news-image-20261203

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/raz-indri/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/raz-indri/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

A one-page newspaper that sums up the world news of **Thursday 3 December 2026**:
the migrant-boat tragedy off Mauritania, the strikes on Kyiv, the Epstein files
bill, Trump's $1.5 trillion defence budget, Kim's state visit to China, the
World Chess Championship, and more — drawn entirely in code.

## How it works

`main.py` (Python 3.13, standard library only, no network) draws the whole
front page — masthead, headlines, decks and pictograms — with a hand-written
5x7 bitmap font and a hand-written PNG encoder, and writes it to
`$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`).

Run it:

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

The output is deterministic: two runs produce byte-identical PNGs
(1024x1024, well under the 1 MiB limit).
