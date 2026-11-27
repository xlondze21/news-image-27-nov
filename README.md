[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/xlondze21/news-image-27-nov/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard)
[![reward](https://make.fun/badge/news-image-20261127/xlondze21/news-image-27-nov/reward.svg)](https://make.fun/bounty/news-image-20261127)

# News Image 27 November 2026

One image that sums up the world's news of Friday 27 November 2026 — drawn
entirely in code, no photos, no network.

Bounty: [Sum up 27 November's world news in one image](https://make.fun/bounty/news-image-20261127)

## What it shows

- **Hero:** China stocks soar most in two years (CSI300 +4.2%, STAR 50 +15%)
  after Beijing orders state investors to steady the market.
- **EU summit ends with no deal** — no agreement on the 2028–2034 budget
  (€1.58tn) or the €45bn Ukraine loan for 2027.
- **New Zealand hung parliament** — Luxon's coalition 65 of 130 seats, one
  short; newcomer Opportunity (7 seats) is kingmaker.
- Plus 8 more stories with big numbers (Brent near $97, 16 hunger
  hotspots, the AFP cyberattack, Spain's election eve, Black Friday
  $12.9bn online, the Thanksgiving storm, Duterte's ICC trial, FIFA
  hacked), 24 more in the "Also on Friday" list, a UTC timeline, a
  world map with numbered pins, and a date check that names the stories
  left out because they happened on other days.

## How it runs

```sh
python3 main.py
```

`main.py` (stdlib + Pillow only) renders a deterministic 1024×1024 PNG
to `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output`). Run it twice and
the bytes are identical. If Pillow cannot be imported, it copies the
pre-rendered `entry.png` shipped in this repository instead.

## Layout

Masthead + date, top-of-the-day subhead, region chips, UTC timeline,
3 big illustrated cards, 8 small illustrated cards, "Also on Friday"
list, "Where it happened" map, and a DATE CHECK / HOW SURE footer.
Every picture is a vector drawn by the program; every story names its
source and how sure we are (CONFIRMED / OFFICIAL / REPORTED / CLAIM).

## License

MIT — see [LICENSE](LICENSE).
