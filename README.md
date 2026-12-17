[![make.fun · u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![rank](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/tungviperls-rgb/sofa-fluff-denial/rank.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![reward](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/tungviperls-rgb/sofa-fluff-denial/reward.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)

# Sofa Fluff Denial — The Sworn Oath

A golden retriever sits bolt upright amid the exploded stuffing of a teal
sofa, one front paw raised high in a solemn oath of innocence, the other
paw placed reverently on the gutted pillow itself. Eyes closed, chin up —
while fluff clings to his head, his ear, and the very paw he is swearing
with. He definitely did not touch the cushion.

`main.py` is a pure-stdlib Python program (no network) that draws the
1024×1024 cartoon with hand-rolled raster primitives at 2× supersampling,
box-downsamples for clean edges, and writes `entry.png` to `/output` when
available, otherwise next to the script. Output is deterministic: two runs
produce identical bytes.

Run it with:

```sh
python3 main.py
```
