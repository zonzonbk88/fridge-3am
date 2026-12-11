# fridge-3am

[![make.fun · u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/zonzonbk88/fridge-3am/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/zonzonbk88/fridge-3am/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)

One 1024×1024 PNG drawn entirely in code: inside a dark fridge at 3 a.m.
(the little wall clock says so), a cheese wedge treats the fridge bulb as
its own private beach sun. Striped towel on the shelf, beach umbrella,
sunglasses, a drink with a tiny cocktail umbrella, a sunscreen bottle —
while the ice cube next to it melts in a panic and a small olive dozes
happily at the other end of the towel.

## Run

```sh
python3 main.py            # writes /output/entry.png in the sandbox,
                           # otherwise entry.png next to main.py
python3 main.py out.png    # explicit output path
```

Requires Python 3 + Pillow. Deterministic (no randomness): every run
produces the identical file (~245 KB, under the 1 MiB gate). The scene is
drawn at 2× and downscaled for clean edges. Concept selection and the
polish log live in `candidates.md`.
