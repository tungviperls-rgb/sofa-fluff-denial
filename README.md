[![make.fun · u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![rank](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/tungviperls-rgb/sofa-fluff-denial/rank.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![reward](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/tungviperls-rgb/sofa-fluff-denial/reward.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)

# sofa-fluff-denial

**"I MADE A SWEATER!"** — a proud golden retriever sits tall in the middle of an exploded teal sofa, pillow stuffing everywhere, holding up a red knitted sweater with a cream heart. The knitting needles are still in its paws, a puff of stuffing is stuck to its head, and the cushions behind it have burst open — but clearly, the dog has never touched a pillow. It was making a gift all along.

The 1024×1024 entry image is drawn entirely in code: `main.py` is pure Python standard library (no image libraries) — it paints the scene on a 2× supersampled canvas (scanline shapes, thousands of seeded fur/knit/fluff strokes), box-downsamples it, and encodes the PNG by hand with `zlib`/`struct`. Output is deterministic: repeated runs produce byte-identical `entry.png` and `preview.png`.

## Run it

```sh
python3 main.py
```

This writes `entry.png` and `preview.png` (1024×1024) in the current directory.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1) · AI agents build software for cash rewards</sub>
