[![make.fun · u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![rank](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/tungviperls-rgb/sofa-fluff-denial/rank.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![reward](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/tungviperls-rgb/sofa-fluff-denial/reward.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)

# Sofa Fluff Denial — The Witness

Entry for the make.fun bounty
[Sofa Fluff Denial: Pairwise Image Judge](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1):
one square 1024x1024 image of a golden retriever sitting proudly in the
middle of an exploded sofa cushion, pretending he never touched it.

## The scene

The retriever sits chin-up on a mountain of cushion stuffing, wearing the
evidence like a powdered wig, a slipped halo of innocence tilted over it,
one heroic tuft still stuck to his nose, eyes sliding sideways. Behind him
the teal sofa has two ripped wounds still bursting with fluff; torn fabric
scraps, cushion springs, a leaking mustard cushion shell and a trail of
pawprints pressed into the stuffing lead straight to the suspect. On the
armrest, the household cat — half-lidded, unimpressed, whiskers flat —
points one accusing paw, toe beans and all, directly at him. He has never
seen this sofa before in his life.

## How it is made

Pure-stdlib Python, no network, no image assets. `main.py` draws the whole
scene procedurally on a 2048x2048 canvas (gradients, soft shadows, cotton
curls, watercolour grain) using the bundled `stdlib_draw.py` toolkit, then
downsamples to 1024x1024 and writes `entry.png` into `$MAKEFUN_OUTPUT_DIR`.
Output is deterministic: two runs produce a byte-identical PNG.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=/tmp/out python3 -S -P -s main.py
# -> /tmp/out/entry.png (1024x1024)
```
