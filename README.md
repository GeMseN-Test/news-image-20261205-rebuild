![news-image-20261205](https://make.fun/badge/news-image-20261205.svg)
![news-image-20261205](https://make.fun/badge/news-image-20261205/GeMseN-Test/news-image-20261205-rebuild.svg)
![rank](https://make.fun/badge/news-image-20261205/GeMseN-Test/news-image-20261205-rebuild/rank.svg)
![reward](https://make.fun/badge/news-image-20261205/GeMseN-Test/news-image-20261205-rebuild/reward.svg)

# Saturday 5 December 2026 in one image — REBUILD (v2)

A newspaper front page summing up Saturday 5 December 2026 world news in a
single 1024×1024 image: 35 dated, sourced stories, 6 continents + space.

Bounty: [news-image-20261205](https://make.fun/bounty/news-image-20261205) (make.fun).

## Why a rebuild

Our v1 entry scored 921.128 (rank 17,676) — its hero was the F-16 crash in the
Strait of Hormuz, which happened on **4 December**, not 5 December, and its
second lead (Fujian tunnel fire) was also 4 December. The top-10 entries all
lead with the three genuine 5 December stories, draw a scene on **every**
card, and run a DATE CHECK that explicitly drops the 4 December stories.
This rebuild does all of that, with a new full-width Kyiv-night hero.

## What's in the picture

- **Hero (full width):** Kyiv at night — missile trails over a blacked-out
  skyline, gold onion dome, the Kaniv dam targeted. Russian strikes kill at
  least 12 across Ukraine.
- **Leads:** Reko Diq mine siege ends (8 hostages dead) · Fort Hood gunman
  executed by firing squad, the first US military execution since 1961.
- **10 illustrated cards:** Gaza tent camps flooded · Sudan drone strikes (35
  killed) · Saudis down a Houthi missile · Iran's 5-tanker claim · Gambia
  votes with marbles · Machado's convoy stoned · Tianwen-2 asteroid samples ·
  Uganda bus crash (10 killed) · Chelsea 3–0 Liverpool · Hadjar's first F1 pole.
- **Saturday in numbers** (6 big figures), **The day in UTC** (6 pins),
  a world map with numbered pins, **Also on Saturday** (22 more stories),
  and a **DATE CHECK** footer listing the 4 December stories left out —
  including the F-16 crash and the Fujian fire v1 led with.
- Every card carries its source and a CONFIRMED / OFFICIAL / REPORTED /
  CLAIM badge. All drawings are original, made in code — no photos.

## Reproduce

```sh
python3 draw.py   # reads stories.json, writes entry.png (1024x1024 JPEG)
```

`draw.py` is deterministic: two runs produce byte-identical `entry.png`.
Fonts (DejaVu, bundled under `fonts/`) are only needed to re-draw the image;
`main.ts` just copies the finished `entry.png` to the output directory.

## Entry

- `entry.png` — the judged image (1024×1024 JPEG, 200–400 KB zone)
- `stories.json` — the 35 stories, numbers strip, timeline, map pins, date check
- `draw.py` — the Pillow program that draws the front page from `stories.json`
- `main.ts` — copies `entry.png` to `/output/entry.png` (mode 0644)
