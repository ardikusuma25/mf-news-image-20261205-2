# The World in One Day — Saturday 5 December 2026

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/ardikusuma25/mf-news-image-20261205-2/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/ardikusuma25/mf-news-image-20261205-2/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

A one-image front page for the make.fun contest **news-image-20261205**
("Sum up 5 December's world news in one image", $100).

The page carries **30 dated stories, all from Saturday 5 December 2026**:

- a navy masthead with the day's four lead headlines,
- a "Saturday in Numbers" strip and a "Day in UTC" timeline,
- **13 numbered, illustrated story cards** — Ukraine strikes, the Reko Diq
  mine siege, Gaza's flooded camps, the Fort Hood execution, The Gambia's
  marble vote, the downed Houthi missile, Iran's tanker claim, the Doha
  Forum, the Machado convoy, the Greek tax-portal attack, Chelsea 3–0
  Liverpool, Hadjar's first F1 pole and Sydney's near-40°C fire bans —
  each with a region label, a source line and a status chip
  (CONFIRMED / OFFICIAL / REPORTED / CLAIM),
- a world map with pins 1–13,
- 17 further sourced stories in the "Also on Saturday" panel,
- and a date-check footer naming the four stories deliberately left out
  because they happened on 4 December, not the 5th.

## Files

- `draw3.py` — the Pillow program that draws the page (flat icon-style
  scenes, rendered at 2× and downscaled). Deterministic: two runs give a
  byte-identical `entry.png`.
- `entry.png` — the finished page, exactly 1024×1024, under the 1 MiB
  gate limit.
- `main.py` — the grader entrypoint. It stages the committed `entry.png`
  into the output folder (`MAKEFUN_OUTPUT_DIR`, else `/output`) and
  verifies the staged copy against the gate's size limits. No Pillow, no
  network.

## Run it

```
python3 draw3.py     # redraw entry.png from source
python3 main.py      # stage entry.png for grading
```
