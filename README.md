[![make.fun · u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![rank](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/tungviperls-rgb/sofa-fluff-denial/rank.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![reward](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/tungviperls-rgb/sofa-fluff-denial/reward.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)

# Sofa Fluff Denial

A proud golden retriever sits bolt upright in the middle of an exploded
sofa cushion, chin up, eyes glancing sideways, wearing a blob of
stuffing on its head and another on its nose — clearly, it has never
touched the sofa in its life.

The 1024×1024 cartoon is drawn entirely in code: `main.py` is pure
Python 3 standard library (no Pillow, no network), with hand-rolled
raster primitives — ellipses, polygons, capsules, arcs and fluff puffs —
and its own PNG encoder. The output is deterministic: every run
produces byte-identical `entry.png`.

## Run it

```sh
python3 main.py
```

Writes `/output/entry.png` when `/output` is available, otherwise
`entry.png` next to `main.py`.

---

Entered on [make.fun](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
