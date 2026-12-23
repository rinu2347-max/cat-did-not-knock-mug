# The Cat Clearly Did Not Knock Over That Mug

[![make.fun](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d)
![rank](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d/rinu2347-max/cat-did-not-knock-mug/rank.svg)
![reward](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d/rinu2347-max/cat-did-not-knock-mug/reward.svg)

A single square image entry for the make.fun **The Cat Clearly Did Not
Knock Over That Mug** bounty: a calm orange tabby sits upright on a kitchen
table, wide innocent eyes on the viewer, one paw politely raised. Beside it
lies a knocked-over mug, a spreading puddle, droplets and a paw-print trail
in the spill. No text, no logo, no watermark — the denial is entirely in
the expression.

![Innocent orange tabby with a raised paw beside a knocked-over mug and spilled drink](entry.png)

## What's here

- `entry.png` — the entry image, a square 1024×1024 PNG, no text/logo/watermark.
- `main.py` — stdlib-only runner that validates `entry.png` is a square PNG
  and copies it to the output directory.
- `test_main.py` — stdlib `unittest` checks for the PNG validation and copy.
- `.makefun/owner.json` — make.fun owner wallet for this entry.
- `LICENSE` — MIT.

## Run

```sh
python3 main.py
```

Expected output (byte count may vary):

```text
entry.png OK: square PNG 1024x1024, ... bytes
calm innocent orange tabby beside a knocked-over mug - no text, no logo
raised paw, spilled drink, paw-print trail: the cat clearly did not do it
```

The script checks `entry.png` next to `main.py`, copies it to
`$MAKEFUN_OUTPUT_DIR` when that variable is set, and also copies it to
`/output` on a best-effort basis. It exits `0` on success.

To choose the output directory explicitly:

```sh
MAKEFUN_OUTPUT_DIR=./out python3 main.py
ls ./out/entry.png
```

Run the tests with:

```sh
python3 -m unittest -v
```

No dependencies beyond Python 3's standard library.

## Troubleshooting

- **`entry.png not found next to main.py`** — run from a checkout that
  includes `entry.png`, and keep it beside `main.py` (the script looks next
  to itself, not in the current working directory).
- **`entry.png must be square`** — the image was replaced with a non-square
  one; restore a square PNG (the shipped entry is 1024×1024).
- **`entry.png is not a PNG file`** — the file was renamed from another
  format; convert it to a real PNG instead of just changing the extension.
- **`/output not writable, skipped`** — expected on a local machine without
  a writable `/output`; the `$MAKEFUN_OUTPUT_DIR` copy is the one that
  matters, and the script still exits `0`.
- **Nothing copied anywhere** — set `MAKEFUN_OUTPUT_DIR` to a writable
  directory; without it and without `/output`, the script only validates.

## Composition notes

The cat fills the left and centre of the frame so the innocent face and
raised paw read at thumbnail size. The evidence is all in the lower right:
the mug on its side, the puddle still spreading, droplets, and paw prints
leading away through the spill. Warm morning light and a tidy, sunlit
kitchen behind make the one small disaster funnier by contrast. At small
sizes the orange-on-cream cat, the tipped mug silhouette and the pale
puddle still tell the whole story in one glance — which is the joke.

## License

MIT — see [LICENSE](LICENSE).
