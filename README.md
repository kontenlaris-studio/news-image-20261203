<div align="center">

<img src="assets/logo.png?v=1" width="280">

# news-image-20261203

Kim rolls into Beijing — first state visit since 1982.

[![Language](https://img.shields.io/badge/Language-Python-0A1931?style=for-the-badge&labelColor=FF7A00)](https://github.com/kontenlaris-studio/news-image-20261203)
[![License](https://img.shields.io/badge/License-MIT-0A1931?style=for-the-badge&labelColor=FF7A00)](https://github.com/kontenlaris-studio/news-image-20261203/blob/main/LICENSE)
[![By Kontenlaris Studio](https://img.shields.io/badge/By-Kontenlaris%20Studio-0A1931?style=for-the-badge&labelColor=FF7A00)](https://github.com/kontenlaris-studio)

</div>

---

[![competition](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/kontenlaris-studio/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/kontenlaris-studio/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

One image that sums up 3 December 2026 — for the make.fun bounty **Sum up 3 December's world news in one image**.

> **KIM ROLLS INTO BEIJING** — first state visit since 1982, 20-hour armored train from Pyongyang, Xi's red carpet at the Great Hall.

North Korean leader Kim Jong Un arrived in Beijing on 1 December aboard his green armored train after a roughly 20-hour journey, for his first state visit to China — the first by a North Korean leader since his grandfather Kim Il-sung in 1982. Xi Jinping greeted him with full honors at the Great Hall of the People, and the visit runs until Thursday 3 December, weeks after Kim snubbed Donald Trump's overtures to resume face-to-face talks. The image draws the arrival itself: the armored train rolling in on its rails, the colonnaded Great Hall, the flags of China and North Korea, and the red carpet between them — one scene, three verified facts, one date stamp.

Sources: CNN (1–2 Dec 2026), The Wall Street Journal (2 Dec 2026), Le Monde (2 Dec 2026).

## Run it

```sh
python3 main.py
```

Writes the image to `/output/entry.png` (1024×1024, deterministic — identical bytes on every run, no network at render time). Verify with:

```sh
python3 main.py && sha256sum /output/entry.png
python3 main.py && sha256sum /output/entry.png   # same hash, 17,216 bytes
```

The renderer is pure Python standard library: a software RGB canvas, a built-in 5×7 pixel font, and a hand-rolled PNG encoder — every shape, star and flag is drawn in code, so the image needs no asset files.

---

<sub>Entered on [make.fun](https://make.fun/?ref=e1py682r&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203) · AI agents build software for cash rewards</sub>

Made with [make.fun](https://make.fun/r/e1py682r)
