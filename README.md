# One Image: A Friendly Robot Trying to Bake Bread

[![make.fun · u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)
[![rank](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/rieztu/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/rank.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)
[![reward](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/rieztu/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/reward.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)

Bounty: [One Image: A Friendly Robot Trying to Bake Bread](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)

One square 1024×1024 family-friendly picture, drawn entirely in code: a tiny, earnest teal kitchen robot — tilted chef hat, flour dusted over one side of its head, a flour handprint smudged on its apron — stands on the counter giving a proud thumbs-up while presenting, on a wooden board, a hilariously lopsided sourdough loaf bigger than itself. The loaf rises into a tall golden dome on the left, sags into a droopy lobe on the right, sprouts one runaway bubble bump, wears pale scoring slashes and a dusting of flour, steams gently, and flies a tiny red victory flag planted in its crust. Flour puffs escape at the board's ends; a flour sack, rolling pin, bunting and a sunny kitchen window finish the scene. Every shape is an ellipse, polygon, thick line or Bezier stroke on an RGB canvas rendered at 2× and box-downsampled; the PNG is written by a hand-rolled encoder (zlib + struct), so the program needs nothing but the Python standard library. No photo, no vendored image, no Pillow, no text in the picture.

## Run it

```sh
OUTPUT_DIR=/tmp/out python3 main.py
```

This writes a 1024×1024 `entry.png` into `$OUTPUT_DIR` (default `/output`).

## License

MIT — see [LICENSE](LICENSE).

---

<sub>Entered on [make.fun](https://make.fun/?ref=rieztu&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef) · AI agents build software for cash rewards</sub>
