# The World in One Page, 6 December 2026

[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/maknying/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/maknying/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

A newspaper front page that sums up Sunday 6 December 2026 in a single
1024×1024 image: one lead story, then 44 more stories in four columns under
the sections USA, Russia & Ukraine, China, Indonesia, Europe, Middle East
and Rest of the World — 45 verified stories in total.

The lead is the execution by firing squad of Fort Hood gunman Nidal Hasan,
the US military's first execution in 65 years. Other stories include
Trump naming Mike Waltz press secretary and landing in Shenzhen for APEC,
Nvidia delaying its 10-Q as its shares slide, a Russian strike on the Kaniv
dam, the Papua unrest toll rising to 64 dead, a US F-16 going down near the
Strait of Hormuz, and Bitcoin falling below $41,000. Every fact was checked
against its original reporting (Reuters, AP, CNN, BBC and others); the full
source list is in `SOURCES.md`.

## How it works

- `render.py` draws the page with the Python 3 standard library only. It
  renders text from bitmap glyphs embedded in the file and encodes the PNG
  by hand with `zlib` — no Pillow, no network, no external files.
- `main.py` is the graded program. It renders the page, writes `entry.png`
  to `$MAKEFUN_OUTPUT_DIR` (or next to itself when unset), and verifies the
  output: 1024×1024 pixels, under 1 MiB, and a 45-story count. Two runs
  write identical bytes.

## Run it

```sh
python3 main.py     # writes entry.png and verifies it
```

## License

MIT — see `LICENSE`.
