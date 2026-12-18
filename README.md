[![make.fun · u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![rank](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/tungviperls-rgb/sofa-fluff-denial/rank.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![reward](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/tungviperls-rgb/sofa-fluff-denial/reward.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)

# Sofa Fluff Denial — "TALK TO MY LAWYER!"

Entry for the make.fun bounty
[Sofa Fluff Denial: Pairwise Image Judge](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1):
one square 1024x1024 image of a golden retriever sitting proudly in the
middle of an exploded sofa cushion, pretending he never touched it.

## The scene

This is now a press conference. The retriever sits chin-up in the
wreckage, cushion stuffing worn as a crown, one tuft still stuck to his
nose, his red tie askew, half-lidded eyes sliding sideways. One paw is
raised in a firm "no questions" stop gesture; the other points straight
at his legal counsel: a tiny chihuahua lawyer in a navy suit, red tie
and round glasses, briefcase in paw, standing on a stack of law books
with one paw raised for silence. "TALK TO MY LAWYER!" Press microphones
thrust in from the foreground and camera flashes pop around the
defendant. Behind him the teal sofa has two ripped wounds bursting with
fluff and exposed springs; a leaked cushion shell, scattered legal
papers, an escaped spring and a pawprint trail through the stuffing are
tagged with numbered evidence markers 1-2-3. On advice of counsel, he
has no further comment.

## How it is made

Pure-stdlib Python, no network, no image assets. `main.py` draws the whole
scene procedurally at 1024x1024 — thousands of seeded painterly strokes
for fur, fluff curls, sofa velvet, wood grain and wall texture, plus a
hand-defined bitmap font for the speech bubble — then encodes the PNG
itself. Output is deterministic: two runs produce a byte-identical PNG.

## Run it

```sh
python3 main.py
# -> ./entry.png (1024x1024), or $MAKEFUN_OUTPUT_DIR/entry.png when set,
#    or /output/entry.png when /output exists
```
