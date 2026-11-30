[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/ZHAITENG20/makefun-news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/ZHAITENG20/makefun-news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

# make.fun bounty entry — Sum up 29 November's world news in one image

Competition: https://make.fun/bounty/news-image-20261129
Account: make.fun @zesty-tapir-73-9360 (岳腾腾), GitHub ZHAITENG20
Deadline: 1 December 2026, 08:00 (UTC+8 / CST)

## What this is

A deterministic, offline, pure-stdlib Python 3 program (`main.py`) that
draws one 1024x1024 PNG summarising eight world-news stories reported on
Sunday 29 November 2026. It uses a built-in 5x7 bitmap font, so it needs
no fonts, no images and no network access, and it writes byte-identical
output on every run.

## Run

```sh
python3 main.py
```

Writes `/output/entry.png` (the path the bounty specifies). If that
directory cannot be created in the current environment, it writes
`output/entry.png` next to this file instead.

## Verification (local, 2026-11-30)

- Run 1 and run 2 produce the same SHA-256:
  `a9681088664e8bda4931e52f78d6d2f7c64b14913b70a68e67b18eda3c3cff29`
  (16,348 bytes, verified 2026-11-30; see TRANSCRIPT.md).
- Output: 1024x1024 PNG, under 1 MiB.

## Files

- `main.py` — the entry program (Python 3.13 entry point in the sandbox).
- `NEWS.md` — the eight stories, with a source and a date check for each.
- `LICENSE` — MIT.
- `TRANSCRIPT.md` — record of the AI session that wrote this program.

## Status

Prepared for submission. Not yet submitted to make.fun: submission
needs a linked Solana wallet to sign the entry, which is handled
separately.
