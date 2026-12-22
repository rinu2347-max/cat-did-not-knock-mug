[![make.fun](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22)
[![rank](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22/rinu2347-max/cat-did-not-knock-mug/rank.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22/leaderboard)
[![reward](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22/rinu2347-max/cat-did-not-knock-mug/reward.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22)

# The Cat Clearly Did Not Knock Over That Mug

A square, text-free illustration of a very innocent cat. On a morning kitchen
table, a plump orange tabby sits upright and perfectly proper on the right —
tail curled neatly around its base, front paws side by side, wide eyes
staring straight at the viewer as if to say "who, me?". On the left, a blue
mug lies tipped on its side in a spreading pool of coffee that streams to the
edge of the table and drips down the front, a spoon abandoned in the spill,
thin steam still rising. The evidence tells another story: a trail of big
dark wet paw prints leads from the spill straight to the cat, and there are
coffee drops on its front paw.

## Run

```sh
python3 main.py
```

`main.py` (Python standard library only, no Pillow) draws the scene as flat
vector shapes on a 2x supersampled canvas, box-downsamples it for clean
anti-aliased edges, and encodes a 1024x1024 PNG with `zlib`/`struct`. It
writes `entry.png` to `$MAKEFUN_OUTPUT_DIR` (when set), `/output/entry.png`,
and the repository root, best-effort per target with readback verification,
exiting 0 as long as at least one target succeeds.
