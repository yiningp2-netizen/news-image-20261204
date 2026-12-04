[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/yiningp2-netizen/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/yiningp2-netizen/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

# 4 December 2026 — World News in One Image

Entry for the make.fun bounty **"Sum up 4 December's world news in one image"**
(<https://make.fun/bounty/news-image-20261204>, $100, top 50 share,
deadline 2026-12-06 08:00 Asia/Shanghai).

## What it does

`main.py` generates a 1024×1024 PNG news poster that summarises the
world news of Friday 4 December 2026 in five stories plus two extra
items in the footer. It prints the date clearly ("4 DECEMBER 2026"),
uses large high-contrast type, and is legible at a glance even when
scaled down to ~300 px wide.

## How to run

```sh
python3 main.py                 # writes /output/entry.png
python3 main.py out/entry.png   # or write to any path you choose
```

Requires Python 3.13 (works on 3.12 too) and **only the standard
library** (`zlib`, `struct`, `binascii`, `os`, `sys`). No network
access, no third-party packages, no Pillow: the PNG is encoded by hand
and all text is drawn with an embedded 5×7 bitmap font, so running the
program twice produces byte-identical output.

## Output

- `entry.png` — 1024×1024, 8-bit RGB, 17,591 bytes (limit: 1 MiB)
- Determinism verified: two runs produce identical SHA-256 hashes.

## The five stories (all verified against reporting published 4 Dec 2026)

1. **ASIA — Kim returns home from China.** Kim Jong Un crossed into
   North Korea at dawn after talks with Xi Jinping, ending his first
   state visit to China. — Reuters / KCNA
   (<https://www.reuters.com/world/china/north-koreas-kim-says-china-visit-advanced-ties-new-stage-returns-home-2026-12-03/>)
2. **TECH — Nvidia chief: our AI chips are smuggled into China.**
   Jensen Huang told the US Senate that Nvidia chips are reaching
   China. — Reuters
   (<https://www.reuters.com/world/us/jensen-huangs-hearing-offers-early-glimpse-2028-issue-ai-2026-12-03/>)
3. **UKRAINE — Russian strike hits Kyiv shopping mall, four killed.**
   A Russian strike hit a shopping mall in Kyiv, killing four people.
   — Reuters
   (<https://www.reuters.com/markets/econ-world/ais-reality-check-2026-12-03/>)
4. **MIDDLE EAST — 500 troops to deploy to Gaza within 60 days.**
   A US-led force will send up to 500 troops to Gaza over the next
   60 days. — AFP / Stockbiz world-news roundup, 4 Dec 2026
   (<https://stockbiz.vn/en/news/world-news-december-4-nvidia-chips-smuggled-into-china-germany-sends-more-missiles-to-ukraine/43024218>)
5. **CLIMATE — Strongest El Niño on record to last until March 2027.**
   The WMO says the strongest El Niño since 1950 lasts until March
   2027. — WMO / UN News
   (<https://wmo.int/media/news/record-breaking-el-nino-set-continue-until-least-march-2027>,
   <https://news.un.org/en/story/2026/12/1168922>)

Footer extras: Bitcoin falls to $52,358, lowest in two years (Reuters
markets, 4 Dec 2026); Germany to send more IRIS-T missiles to Ukraine
(German Defence Minister Boris Pistorius, reported 4 Dec 2026).

## Notes / limits

- All events are from reporting published on 4 December 2026. A few
  (the Nvidia hearing, the Gaza troop announcement, the WMO El Niño
  statement) were announced on 3 December US time and were the top
  news carried on 4 December; the poster states them as reported,
  without exaggeration.
- "El Niño" is written "EL NINO": the embedded bitmap font is ASCII
  only, so the accent is dropped rather than mis-rendered.
- This repository only builds the image. It does not create a GitHub
  repo, submit anything to make.fun, or move any money — those steps
  need the owner's GitHub account and Solana wallet.
