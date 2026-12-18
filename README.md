<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.svg">
  <img alt="SynthID Detector: finds the invisible watermark in AI images from Google and OpenAI, offline, on a laptop CPU" src="docs/assets/banner-light.svg" width="860">
</picture>

[![CI](https://github.com/ArthurWarlop/SynthID-AI-Watermark-Detector/actions/workflows/ci.yml/badge.svg)](https://github.com/ArthurWarlop/SynthID-AI-Watermark-Detector/actions/workflows/ci.yml)
[![Version 0.3](https://img.shields.io/badge/version-0.3-blue)](docs/RESULTS.md)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)](pyproject.toml)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green)](LICENSE)
[![Offline](https://img.shields.io/badge/runs-offline%2C%20no%20API-555)](#quick-start)

**[Quick start](#quick-start)** · **[Results](#results)** · **[How it works](#how-it-works)** · **[Limitations](#limitations-and-responsible-use)**

</div>

SynthID is the invisible watermark that Google DeepMind puts in images made by Gemini, Nano Banana
and Imagen, and that OpenAI now uses too. You can't see it, and Google's own checker needs you to
upload the image. This tool finds it **on your own machine**: no account, no API, no network, just
NumPy and a laptop CPU.

```console
$ synthid-detector check image.png
image.png: pattern found: google-b (Google; PCE 624, z 5.7)
```

> [!NOTE]
> **Independent project.** It is not made, endorsed or checked by Google. "SynthID" is Google's
> name for its watermark and is used here only to say what this tool looks for. For an
> authoritative answer, use Google's [SynthID Detector](https://synthid.com).

## Highlights

- 🎯 **97% of original Nano Banana images found**, on 468 images from public datasets the
  detector never saw. "Original" means at the generator's own size, not resized or
  re-saved by anyone else ([what each test means](#what-each-test-means)).
- ✂️ **Still 96% after a crop, a resize or a screenshot** of those images.
- 🛡️ **0.8% of real photos wrongly flagged**, on 1,200 real photos never seen, and at most 0.8%
  under any edit. Images from 8 other generators: at most 0.9%.
- 🤝 **Agrees with Google's own detector** on all 9 Google and control images checked by hand so
  far.
- 🏢 **Three watermarks, two companies:** Google's current and earlier SynthID patterns, and
  OpenAI's.
- 💻 **Small and offline:** 1 to 5 seconds a check on a laptop CPU, three dependencies (NumPy,
  Pillow, SciPy) and 19 MB of pattern files. No GPU, no model download, no telemetry.
- 📏 **Honest numbers:** every result comes with its sample size and a 95% interval, every
  held-out test is fixed in writing before scoring, and the weak spots are published too.

## Quick start

You need Python 3.11 or later.

```bash
pip install git+https://github.com/ArthurWarlop/SynthID-AI-Watermark-Detector
synthid-detector check photo.jpg other.png
```

From Python:

```python
from synthid_detector import detect

result = detect("photo.jpg")
print(result.detected, result.pattern, result.company)  # e.g. True google-b Google
```

| Option | What it does |
|---|---|
| `-v` | Shows every pattern's score |
| `--json` | Prints machine-readable output |
| `--no-search` | Skips the scale search: faster, but misses crops and screenshots |
| `synthid-detector patterns` | Lists the known patterns and their thresholds |

The exit code is 2 when a pattern is found, so the command works in scripts. An image with a
pattern stops early; an image without one goes through the whole search.

## Results

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/held-out-dark.svg">
  <img alt="Held-out test of version 0.2. 97% of 468 original Nano Banana images found; 96% after a crop, a resize or a screenshot; 0.8% of 1,200 real photos wrongly flagged. Bars: original Nano Banana 97.0%, Treasure's wide and large Nano Banana Pro 50.8%, Nano Banana re-saved as JPEG by others 11.0%, all pooled 64.9%, real photos 0.8%, other generators 0.2%." src="docs/assets/held-out-light.svg" width="860">
</picture>

These are **held-out** numbers for version 0.2. It was frozen, the test was written down first
([docs/PROTOCOLS.md](docs/PROTOCOLS.md)), and then 3,403 images from public datasets it had never
seen were scored once. No threshold was touched afterwards. Version 0.3 adds the sizes of Nano
Banana 2 and Nano Banana Pro to the search; it has not had a held-out test of its own yet.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/edits-dark.svg">
  <img alt="Original Nano Banana images after edits: 97% as generated, 96% cropped, 96% at half size, 97% as a screenshot, 72% after saving as JPEG 95, 18% after JPEG 75. Real photos wrongly flagged: 0.8, 0.4, 0.8, 0.4, 0.7 and 0.3%." src="docs/assets/edits-light.svg" width="860">
</picture>

### What each test means

The images, each from a public dataset:

| Images | What they are | n | Found |
|---|---|---:|---:|
| **Original Nano Banana images** | Files at Nano Banana's own sizes (1024 x 1024 to 1536 x 672), not resized or re-saved by anyone else: Treasure's Nano Banana folder (405, PNG) and So-Fake's Nano Banana images (63, 1024 x 1024, PNG or JPEG) | 468 | **97.0%** |
| Nano Banana Pro, wide and large | Treasure's Nano Banana Pro files, all wide (about 16:9) and mostly large: 1408 x 768, 2816 x 1536 (2K) and 5632 x 3072 (4K). Found at 23%, 63% and 71% by size | 376 | 50.8% |
| Nano Banana re-saved as JPEG by others | Images someone resized to sizes Google doesn't make (1280 x 704, 1920 x 1080) and saved as JPEG before OpenFake collected them | 181 | 11.0% |
| All of the above, pooled | The three rows together | 1,025 | 64.9% |
| Real photos | Camera photos, phone photos and app screenshots from 7 datasets (AIGI-26, NTIRE, RRDataset, RAISE, RICO, Wikimedia Commons, HDR+) | 1,200 | 0.8% flagged |
| Other generators | 80 images each from FLUX, Midjourney, Qwen-Image, Seedream, Hunyuan-Image, Recraft, Ideogram and Stable Diffusion, which don't use SynthID | 640 | 0.2% flagged |

The edits, each applied to every image:

| Edit | What it does |
|---|---|
| As generated | Nothing: the file as stored |
| Cropped | Keeps a random 60 to 95% of each side |
| Half size | Scales the image to 50% |
| Screenshot | Rescales by 0.6 to 1.4 and adds a border of 8 to 40 px, saved as PNG, like a screenshot of the image on a screen |
| JPEG 95 | Saves as JPEG at quality 95, the format Gemini uses for the images it serves |
| JPEG 75 | Saves as JPEG at quality 75, a common setting when images are shared online |

### Where it falls short

- **One set of wide Nano Banana Pro images:** about half of Treasure's are found. Being wide is
  not the cause: on another public set, 99 to 100% of 213 Nano Banana Pro PNGs at 1408 x 768
  and other wide sizes are found as generated, cropped, halved or screenshotted (design
  numbers). Why Treasure's copies differ is not known.
- **JPEG:** 72% of original images are found after JPEG 95, and 18% after JPEG 75. Images that
  were resized and saved as JPEG before they reach you are mostly missed (11%).
- **Imagen:** 0 to 38% depending on the dataset, and some public Imagen sets carry no SynthID at
  all.

Pooled over all three Nano Banana sources, version 0.2 finds 64.9% [61.9, 67.7], short of the 95%
I set as the first target before building it. Full tables, the design-set numbers, the earlier
held-out test of version 0.1, the targets and the check against Google's detector are in
**[docs/RESULTS.md](docs/RESULTS.md)**.

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/peak-dark.svg">
  <img alt="Correlation with the google-b pattern at every shift: a Nano Banana 2 image shows one sharp peak at zero shift (PCE 10,277); a real photo shows no peak (PCE 20). The threshold is 46.5." src="docs/assets/peak-light.svg" width="860">
</picture>

SynthID adds the same faint, fixed pattern to the fine noise of every image a model makes. Average
the noise of a few hundred public watermarked images and the pictures cancel out, leaving that
pattern. To check a new image, the detector lines up its noise with each known pattern. A
watermarked image gives one sharp peak; any other image gives flat noise.

```mermaid
flowchart LR
    A[Image] --> B[Stretch to 1024 x 1024]
    B --> C[Keep only the fine noise]
    C --> D[Correlate with each pattern,<br/>over scales and Google's sizes]
    D --> E{Peak above the<br/>calibrated threshold?}
    E -- yes --> F[Pattern found:<br/>company and model family]
    E -- no --> G[No known pattern]
```

<details>
<summary><b>The six steps in detail</b></summary>

1. **Same frame for every image.** The image is stretched to 1024 x 1024. SynthID's pattern scales
   with the image, so a 2048 px original and its 1024 px copy line up, and so does a non-square
   image once stretched.
2. **Fine noise only.** The detector subtracts a blurred copy of the image, which removes most of
   the picture and keeps the fine noise where the watermark lives, mostly in the colour channels.
3. **Compare with each known pattern.** The detector correlates the image's noise with each pattern
   at every position (phase-only correlation, scored by the peak-to-correlation energy, PCE) and
   over a range of scales, which covers crops, resizes and screenshot borders.
4. **Google's own sizes.** For the newer Google pattern, the detector also places the image,
   unscaled, on each size Google generates at, so a crop keeps the pattern where it was. When the
   image's shape matches one of those sizes after any flat border is trimmed, as in a screenshot,
   it is resized back to that size and scored there too.
5. **JPEG.** Compression wipes out most of the pattern, so the Google patterns also have a second
   statistic, a matched filter learned on compressed images. It ignores the frequencies of JPEG's
   8 x 8 block grid, which any JPEG has. For the newer Google pattern it is added to the PCE map,
   so it also works after a crop or a rescale.
6. **Decision.** A pattern is found when its PCE or its JPEG statistic passes a threshold. The
   thresholds are chosen so that at most 1% of real photos, and 1% of images from generators
   without SynthID, are flagged under each test condition.

</details>

### Watermarks it knows

Each company's images, and each generation of models, carry a different fixed pattern, so the
detector keeps one pattern per watermark:

| Pattern | Company | Models |
|---|---|---|
| `google-b` | Google | Nano Banana, Nano Banana 2, Nano Banana Pro; Imagen 4 where watermarked |
| `google-a` | Google | Gemini 2.0 Flash; Imagen 3 where watermarked |
| `openai-a` | OpenAI | gpt-image-2, gpt-image-2.5 |

Not covered yet: Nano Banana 3 (no public image set so far), and video, audio and text. A new
pattern needs about 200 public images ([docs/PATTERNS.md](docs/PATTERNS.md)).

## Limitations and responsible use

- **Not finding a pattern does not mean an image is real.** Many generators carry no SynthID,
  SynthID can be switched off in some products, and new models may use a pattern not added yet.
- **Finding a pattern is strong evidence, not proof.** About 1 real photo in 100 can pass a
  threshold under some edits. Use it as one signal among others.
- **Screenshots of apps and web pages are its weak spot.** Up to 10 in 100 are flagged on the
  design set, against 1 in 100 for photos.
- **JPEG is its main weakness.** On held-out images, about 1 in 5 Nano Banana images is found after
  JPEG 75, and images that were resized and saved as JPEG before they reached you are mostly
  missed. Gemini 2.0 Flash and Imagen 3 images are rarely found after any JPEG compression.
- **Not every copy of a wide image is found.** Wide Nano Banana Pro PNGs as generated are found,
  but only about half of one public set's wide and large Pro images were, even unmodified, and
  2K and 4K images have only been tested on that set.
- **Strong edits defeat it.** A screenshot of a screenshot, heavy compression combined with a
  crop, or deliberate attacks can remove the pattern.
- **Detection only.** This repository contains no code that removes, weakens or adds a watermark,
  and will not accept any.
- **Built only from public datasets.** No image was generated through Gemini, the Gemini app or
  any other company's API to build it. Google's SynthID Detector was only used by hand, to check
  a small sample.

## What's next

The detector works, and it can still get better. Done and still to do, in order:

1. **Wide images (version 0.3, done):** the pattern sits in wide Nano Banana Pro images exactly
   where the detector already looks. What was missing were Nano Banana 2 and Pro's own sizes in
   the search, so a JPEG image cropped from a wide one lost the pattern. Version 0.3 adds them:
   on 1408 x 768 Pro images first saved as JPEG 95 and then cropped, 38% were found before and
   65% now, with false positives still at most 1% (design numbers).
2. **JPEG:** make the JPEG statistic work on non-square images, and hold up after JPEG 75.
3. **A new held-out test** on public images not used so far, with 2K and 4K images, so version
   0.3's numbers are as honest as version 0.2's.
4. **Nano Banana 3**, once a public image set exists.

## Contributing

New patterns are welcome when they are learned from public images, with their source and licence
recorded in [docs/PATTERNS.md](docs/PATTERNS.md). Run `uv sync` and `uv run pytest` before a pull
request. The figures in this README are drawn by `scripts/readme_figures.py` from the numbers in
[docs/RESULTS.md](docs/RESULTS.md).

## Citation

```bibtex
@software{warlop2026synthid,
  author  = {Warlop, Arthur},
  title   = {SynthID AI Watermark Detector},
  year    = {2026},
  version = {0.3.0},
  url     = {https://github.com/ArthurWarlop/SynthID-AI-Watermark-Detector}
}
```

## Licence

Apache-2.0 ([LICENSE](LICENSE)). Pattern sources and their licences are in
[docs/PATTERNS.md](docs/PATTERNS.md).
