<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.svg">
  <img alt="SynthID Detector: finds the invisible watermark in AI images from Google and OpenAI, offline, on a laptop CPU" src="docs/assets/banner-light.svg" width="860">
</picture>

[![CI](https://github.com/ArthurWarlop/SynthID-AI-Watermark-Detector/actions/workflows/ci.yml/badge.svg)](https://github.com/ArthurWarlop/SynthID-AI-Watermark-Detector/actions/workflows/ci.yml)
[![Version 0.2](https://img.shields.io/badge/version-0.2-blue)](docs/RESULTS.md)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)](pyproject.toml)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green)](LICENSE)
[![Offline](https://img.shields.io/badge/runs-offline%2C%20no%20API-555)](#quick-start)

**[Quick start](#quick-start)** · **[Results](#results)** · **[How it works](#how-it-works)** · **[Limitations](#limitations-and-responsible-use)** · **[FAQ](#faq)**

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

- 🎯 **97% of Nano Banana images found** on held-out sources it never saw, for images as Google
  makes them, and **still 96 to 97%** after a crop, a halving or a screenshot. Across every
  held-out source, including resized JPEGs and wide images, it is 65% ([Results](#results)).
- 🛡️ **At most 1 real photo in 100 flagged**, checked on 1,200 real photos and 640 images from
  8 other generators, none seen during design, in each of ten test conditions.
- 🤝 **Agrees with Google's own detector** on all 9 Google and control images checked by hand so
  far.
- 🏢 **Three watermarks, two companies:** Google's current and earlier SynthID patterns, and
  OpenAI's.
- 💻 **Small and offline:** 1 to 5 seconds a check on a laptop CPU, three dependencies (NumPy,
  Pillow, SciPy) and 19 MB of pattern files. No GPU, no model download, no telemetry.
- 📏 **Honest numbers:** every result comes with its sample size and a 95% interval, held-out
  tests are announced before scoring, and the failures are published next to the wins.
- 🔒 **Detection only:** no code here removes, weakens or forges a watermark.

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
  <img alt="Held-out test of version 0.2. Found: all Nano Banana images 64.9%, first Nano Banana as generated 97.0%, So-Fake Nano Banana 96.8%, Nano Banana Pro wide and large 50.8%, Nano Banana re-saved as JPEG 11.0%. Flagged: real photos 0.8%, other generators 0.2%." src="docs/assets/held-out-light.svg" width="860">
</picture>

These are **held-out** numbers: version 0.2 was frozen, the test was announced in public
([protocol](https://github.com/ArthurWarlop/mpaid/issues/125#issuecomment-7807292269)), and then
3,403 images it had never seen were scored once.

On images as Google makes them, at Google's own sizes, it finds nearly all of them: 97% of the
first Nano Banana's images and 97% of So-Fake's Nano Banana images. Two kinds of image pull the
pooled rate down to 65%: Nano Banana Pro's wide and very large images (every image I designed on
was square), and images that someone resized and saved as JPEG before they were collected.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/edits-dark.svg">
  <img alt="Held-out detection after edits. First Nano Banana: 97, 96, 97, 97 and 14% as generated, cropped, at half size, screenshotted and after JPEG 75. All Nano Banana: 65, 51, 64, 58 and 20%. Real photos flagged: 0.8, 0.4, 0.8, 0.4 and 0.3%." src="docs/assets/edits-light.svg" width="860">
</picture>

Crops, resizing and screenshots barely matter for images at Google's sizes. JPEG at quality 75 is
the main weakness: the JPEG statistic was learned on square images only.

### Where it stands against its targets

I set three levels before building it. Each one requires that at most 1% of real photos are
flagged, and that the numbers come from Google images of a source not used to build the detector.

| Level | Target | Version 0.2, held-out | |
|---|---|---|---|
| 1 | At least 95% of unmodified Nano Banana images | 64.9% [61.9, 67.7] | ❌ not yet |
| 2 | At least 80% after a crop, JPEG 75, half size and a screenshot | 51%, 20%, 64%, 58% | ❌ not yet |
| 3 | Level 2 on Imagen 3 and 4 and Gemini 2.0 Flash too | Imagen 0 to 38%, by source | ❌ not yet |
| | At most 1% of real photos flagged, in every condition | at most 0.8% | ✅ holds |

Full tables, the design-set numbers, the earlier held-out test of version 0.1 and the check against
Google's detector are in **[docs/RESULTS.md](docs/RESULTS.md)**.

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/peak-dark.svg">
  <img alt="Correlation with the google-b pattern at every shift: a Nano Banana 2 image shows one sharp peak at zero shift (PCE 10,277); a real photo shows no peak (PCE 20). The threshold is 47." src="docs/assets/peak-light.svg" width="860">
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
- **Screenshots of apps and web pages are its weak spot.** Up to 7 in 100 are flagged on the
  design set, against 1 in 100 for photos.
- **JPEG is its main weakness.** On held-out images, about 1 in 5 Nano Banana images is found after
  JPEG 75, and images that were resized and saved as JPEG before they reached you are mostly
  missed. Gemini 2.0 Flash and Imagen 3 images are rarely found after any JPEG compression.
- **Wide and very large images are often missed.** Only about half of Nano Banana Pro's wide images
  (1408 x 768 to 5632 x 3072) are found, even unmodified.
- **Strong edits defeat it.** A screenshot of a screenshot, heavy compression combined with a
  crop, or deliberate attacks can remove the pattern.
- **Detection only.** This repository contains no code that removes, weakens or adds a watermark,
  and will not accept any.

## Roadmap

- [x] Google's current and earlier patterns, and OpenAI's
- [x] Crops, resizes and screenshots of images at Google's sizes
- [x] False positives held at 1% on real photos never seen
- [ ] Wide and very large Nano Banana Pro images
- [ ] JPEG on non-square images, and images re-saved before they reach you
- [ ] A new held-out test, on a source not used so far
- [ ] Nano Banana 3, once a public image set exists

## FAQ

<details>
<summary><b>Is this Google's SynthID Detector?</b></summary>

No. It is an independent detector built only from public images. Google's detector at
[synthid.com](https://synthid.com) is built by the people who made the watermark and is the
authoritative answer. This tool finds the fixed patterns that the watermark leaves, so it can run
offline and on many images at once.
</details>

<details>
<summary><b>Can it tell me an image is real?</b></summary>

No. It can only say that it found a known SynthID pattern, or that it found none. Most generators
don't use SynthID at all.
</details>

<details>
<summary><b>Were any images generated to build it?</b></summary>

No. The patterns are learned only from public image datasets. No image was generated through
Gemini, the Gemini app or any vendor API, and Google's portal was only used by hand to check a
small sample.
</details>

<details>
<summary><b>Can it remove or fake a watermark?</b></summary>

No, and it never will. The repository contains detection code only.
</details>

<details>
<summary><b>How do I add a pattern for a new model?</b></summary>

Collect about 200 public images from the model, run `synthid-detector build`, and recalibrate the
thresholds. [docs/PATTERNS.md](docs/PATTERNS.md) lists every pattern's sources and their licences.
</details>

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
  version = {0.2.0},
  url     = {https://github.com/ArthurWarlop/SynthID-AI-Watermark-Detector}
}
```

## Licence

Apache-2.0 ([LICENSE](LICENSE)). Pattern sources and their licences are in
[docs/PATTERNS.md](docs/PATTERNS.md). It grew out of [MPAID](https://github.com/ArthurWarlop/mpaid),
an open, local-first AI-image detector.
