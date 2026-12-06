# THE MONDAY GLOBE — Today's News in One Image

[![make.fun](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202.svg)](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/ChristaNavisa/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/rank.svg)](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/ChristaNavisa/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/reward.svg)](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)

A pure-stdlib Python program that draws one newspaper front page —
**THE MONDAY GLOBE** — summing up the world news of Monday 7 December 2026
in a single 1024x1024 PNG image.

## What it does

`main.py` (Python 3, standard library only — no network, no clock, no
randomness) renders a classic newspaper front page:

- **Lead story:** the 2,000kg car-bomb attack on Barrick's Reko Diq
  copper-gold mine in Balochistan, Pakistan (Reuters).
- **Six more stories across regions:** Gaza, The Gambia, Britain/Doha,
  Sri Lanka, Australia, and sport — each with a short headline, one or
  two sentences of sourced fact, and a small drawn scene.
- Every story names its source and is dated **Monday 7 December 2026**
  on the page.

## Run

```sh
python3 main.py            # writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png)
python3 main.py v1         # layout v1 (default): lead on top, 2x3 story grid
python3 main.py v2         # layout v2: lead on top, 3x2 story grid
python3 main.py v3         # layout v3: lead art on the left
```

The output is deterministic: repeated runs produce byte-identical PNGs.

## Competition

[Today's News in One Image: sum up Monday 7 December 2026 in a single page](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)
on [make.fun](https://make.fun).
