<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.svg">
  <img alt="SynthID Detector: finds the invisible watermark in AI images from Google and OpenAI, offline, on a laptop CPU" src="docs/assets/banner-light.svg" width="860">
</picture>

[![CI](https://github.com/ArthurWarlop/SynthID-AI-Watermark-Detector/actions/workflows/ci.yml/badge.svg)](https://github.com/ArthurWarlop/SynthID-AI-Watermark-Detector/actions/workflows/ci.yml)
[![Version 0.3](https://img.shields.io/badge/version-0.3-blue)](docs/RESULTS.md)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)](pyproject.toml)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green)](LICENSE)

</div>

Google hides an invisible watermark, SynthID, in images made by Gemini, Nano Banana and Imagen,
and OpenAI now does the same with gpt-image-2. You can't see it, and the only official way to
check an image is to upload it to Google.

This tool checks for it on your own computer. It needs no account, no GPU and no network
connection, and a check takes 1 to 5 seconds on a laptop CPU.

```console
$ synthid-detector check image.png
image.png: pattern found: google-b (Google; PCE 624, z 5.7)
```

On public images it had never seen, it found 97% of Nano Banana images as they came out of the
generator, and still 96% after a crop, a resize or a screenshot. It wrongly flagged 0.8% of real
photos.

> [!NOTE]
> This is an independent project. It is not made, endorsed or checked by Google. "SynthID" is
> Google's name for its watermark, used here only to say what this tool looks for. For an
> authoritative answer, use Google's [SynthID Detector](https://synthid.com).

## Watermarks it knows

Each company, and each generation of its models, leaves a different pattern. The detector knows
three:

| Pattern | Company | Models |
|---|---|---|
| `google-b` | Google | Nano Banana, Nano Banana 2 and Nano Banana Pro; Imagen 4 where watermarked |
| `google-a` | Google | Gemini 2.0 Flash; Imagen 3 where watermarked |
| `openai-a` | OpenAI | gpt-image-2 and gpt-image-2.5 |

Nano Banana 3 isn't covered yet, because there is no public set of its images to learn from.
Video, audio and text aren't covered either.

## Install and use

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
| `--no-search` | Skips the search over scales and sizes: faster, but misses crops and screenshots |
| `synthid-detector patterns` | Lists the known patterns and their thresholds |

The command exits with code 2 when it finds a pattern, so you can use it in scripts. Its only
dependencies are NumPy, Pillow and SciPy, plus 19 MB of pattern files that ship with it.

## Results

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/results-dark.svg">
  <img alt="Share of Nano Banana images found by version 0.2 after each edit. Original Nano Banana images (n = 468): 97% as generated, 96% cropped, 96% at half size, 97% as a screenshot, 72% after JPEG 95, 18% after JPEG 75. Wide and large Nano Banana Pro (n = 376): 51, 15, 49, 34, 48 and 27%. Nano Banana re-saved by others (n = 181): 11, 10, 10, 10, 9 and 8%." src="docs/assets/results-light.svg" width="860">
</picture>

I froze version 0.2 and wrote down the test before running it
([docs/PROTOCOLS.md](docs/PROTOCOLS.md)). Then I scored 3,403 images from public datasets the
detector had never seen, once. No threshold was changed afterwards. The chart shows the Nano
Banana part of that test.

The three rows are three kinds of Nano Banana image:

| Row | What the images are | Datasets |
|---|---|---|
| Original Nano Banana images | Files at the size Nano Banana made them (1024 x 1024 up to 1536 x 672), never resized or re-saved: 405 PNGs, and 63 images of 1024 x 1024 stored as PNG or JPEG | [Treasure](https://huggingface.co/datasets/ThreeLiu/Treasure), [So-Fake-OOD](https://huggingface.co/datasets/saberzl/So-Fake-OOD) |
| Wide and large Nano Banana Pro | Nano Banana Pro images at 1408 x 768, 2816 x 1536 (2K) and 5632 x 3072 (4K), all PNG. Found as generated: 23%, 63% and 71% by size | [Treasure](https://huggingface.co/datasets/ThreeLiu/Treasure) |
| Nano Banana re-saved by others | Images that someone resized to sizes Google doesn't make (such as 1920 x 1080) and saved as JPEG before the dataset collected them | [OpenFake](https://huggingface.co/datasets/ComplexDataLab/OpenFake) |

Each image was also tested after five edits, each applied to the original file:

| Edit | What it does |
|---|---|
| Cropped | Keeps a random 60 to 95% of each side |
| Half size | Scales the image down to 50% |
| Screenshot | Rescales by 0.6 to 1.4 and adds a border of 8 to 40 px, as when you screenshot an image on a screen |
| JPEG 95 | Saves as JPEG at quality 95, the format Gemini uses for the images it serves |
| JPEG 75 | Saves as JPEG at quality 75, a common setting when images are shared online |

### Images without a watermark

A detector is only useful if it stays quiet on everything else, so the same test included images
that carry no SynthID:

- **1,200 real photos** from seven public datasets:
  [AIGI-26](https://huggingface.co/datasets/Kingsun250/AIGI-26),
  [NTIRE 2026](https://huggingface.co/datasets/deepfakesMSU/NTIRE-RobustAIGenDetection-val),
  [RRDataset](https://zenodo.org/records/14963880),
  [RAISE](https://loki.disi.unitn.it/RAISE/download.html),
  [Rico](https://interactionmining.org/archive/rico) (app screenshots),
  [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Photographs_by_camera) (phone
  photos) and [HDR+](https://hdrplusdata.org/dataset.html). 0.8% were flagged as they are, and at
  most 0.8% after any edit.
- **640 images from eight generators that don't use SynthID**, 80 each: FLUX, Hunyuan-Image,
  Midjourney, Qwen-Image and Seedream from Treasure, Ideogram from
  [Community Forensics](https://huggingface.co/datasets/OwensLab/CommunityForensics-Eval), Recraft
  from OpenFake, and Stable Diffusion from [Synthbuster](https://zenodo.org/records/10066460).
  0.2% were flagged as they are, and at most 0.9% after any edit.

### What version 0.3 changed

Version 0.3 also searches the image sizes of Nano Banana 2 and Nano Banana Pro, which version 0.2
didn't know. This matters when a JPEG of a wide image is cropped. On 150 wide Nano Banana Pro
images from [kaupane/nano-banana-pro-gen](https://huggingface.co/datasets/kaupane/nano-banana-pro-gen),
saved as JPEG 95 and then cropped, version 0.2 found 38% and version 0.3 finds 65%, with false
positives still at most 1%. Those images were used to find the change, so this isn't a held-out
result: version 0.3 hasn't had a held-out test yet.

Every table, the earlier tests, and a hand check against Google's own detector (the two agree on
all 9 Google and control images checked so far) are in [docs/RESULTS.md](docs/RESULTS.md).

## How it works

SynthID adds the same faint pattern to the fine noise of every image a model makes. In a single
image, that noise is mostly the picture itself: edges, texture and grain. Average the noise of
many watermarked images, and the pictures cancel out while the pattern stays.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/pattern-dark.svg">
  <img alt="The same 32 by 32 pixel corner of the fine colour noise, averaged over 1, 10 and 100 Nano Banana images, next to the google-b pattern and to 100 real photos. The single image shows the outline of its picture; the 100-image average looks like the pattern (correlation 0.67); the real photos don't (correlation 0.00)." src="docs/assets/pattern-light.svg" width="860">
</picture>

One image already lines up with the pattern a little (r = 0.23). At 100 images the average looks
like the pattern, and 100 real photos show nothing of it. The `google-b` pattern shipped with the
detector is the average of 3,312 Nano Banana images from
[T2I-CoReBench](https://huggingface.co/datasets/lioooox/T2I-CoReBench-Images).

To check a new image, the detector slides its noise over each known pattern and looks for one
position where they match. A watermarked image gives a single sharp peak; any other image gives
flat noise.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/peak-dark.svg">
  <img alt="Correlation with the google-b pattern at every shift: a Nano Banana 2 image shows one sharp peak at zero shift (PCE 10,277); a real photo shows no peak (PCE 20). The threshold is 46.5." src="docs/assets/peak-light.svg" width="860">
</picture>

Step by step:

1. **Same frame.** The image is stretched to 1024 x 1024. SynthID's pattern stretches with the
   image, so a 2048 px original, its 1024 px copy and a wide image all line up with it.
2. **Fine noise only.** The detector subtracts a blurred copy of the image. That removes most of
   the picture and keeps the fine noise, where the watermark lives, mostly in the colour
   channels.
3. **Compare.** It correlates that noise with each pattern at every position, and scores the
   peak by how much it stands out from the rest (the peak-to-correlation energy, PCE). It repeats
   this over a range of scales, which covers resizes and screenshot borders.
4. **Google's own sizes.** Google generates images at a fixed list of sizes. The detector also
   places the image, unscaled, on each of them, so a crop keeps the pattern where it was. A
   screenshot whose shape matches one of these sizes is scaled back to it first.
5. **JPEG.** Compression wipes out most of the pattern, so the Google patterns have a second
   test, learned on compressed images, that ignores the 8 x 8 block grid every JPEG has.
6. **Decision.** A pattern is reported when either score passes its threshold. The thresholds
   are set so that at most 1% of real photos, and 1% of images from generators without SynthID,
   are flagged after any of the edits above.

Each pattern's sources, image lists and licences are in [docs/PATTERNS.md](docs/PATTERNS.md).

## Further improvements

The detector is reliable on images in the form the generator made them, and on light edits of
those. It is weaker in these cases:

- **JPEG.** After JPEG 95, 72% of original images are still found; after JPEG 75, only 18%.
  Images that were resized and saved as JPEG before they reached you are mostly missed (11%).
  Gemini 2.0 Flash and Imagen 3 images are rarely found after any JPEG compression.
- **One set of wide Nano Banana Pro images.** Only about half of Treasure's wide and large Pro
  images are found, even unedited. Being wide is not the cause: on another public set, 99 to 100%
  of wide Pro PNGs are found as generated, cropped, halved or screenshotted. Why Treasure's copies
  differ is not known.
- **Imagen.** 0 to 38% are found depending on the dataset, and some public Imagen sets carry no
  SynthID at all.
- **App and web screenshots.** These are flagged more often than photos: up to 10 in 100 on the
  images used to build the detector, against 1 in 100 for photos. Flat interfaces with repeated
  elements look a little like the patterns.
- **Strong edits.** A screenshot of a screenshot, heavy compression combined with a crop, or a
  deliberate attack can remove the pattern.

So read a result with care. Not finding a pattern doesn't mean an image is real: many generators
don't use SynthID, it can be switched off in some products, and newer models may use a pattern
the detector doesn't know yet. Finding one is strong evidence, not proof: about 1 real photo in
100 passes a threshold under some edits.

What I'm working on next, in order:

1. **JPEG 75 on non-square images.** The JPEG test was learned on square images only, which
   explains most of the loss after JPEG 75.
2. **A new held-out test**, on public images not used so far and with 2K and 4K images, to measure
   version 0.3 the same way as version 0.2.
3. **Nano Banana 3**, once a public set of its images exists.

Two things won't change. The detector is built only from public datasets: no image was generated
through Gemini or any other company's API to build it, and Google's SynthID Detector was only used
by hand, to check a small sample. And this repository only detects watermarks. It contains no code
that removes, weakens or adds one, and won't accept any.

## Contributing

New patterns are welcome when they are learned from public images, with their source and licence
recorded in [docs/PATTERNS.md](docs/PATTERNS.md). Run `uv sync` and `uv run pytest` before opening
a pull request. The figures in this README are drawn by `scripts/readme_figures.py` from the
numbers in [docs/RESULTS.md](docs/RESULTS.md).

## Licence

Apache-2.0 ([LICENSE](LICENSE)). Pattern sources and their licences are in
[docs/PATTERNS.md](docs/PATTERNS.md).
