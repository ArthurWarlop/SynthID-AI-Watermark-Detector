# SynthID AI Watermark Detector

An offline detector for the invisible watermark that SynthID puts in AI-generated images, across
the companies that use it. It runs on a laptop CPU, with no account, no API and no network.

> **Independent project.** It is not made, endorsed or checked by Google. "SynthID" is Google's
> name for its watermark; it is used here only to say what this tool looks for. For an
> authoritative answer, use Google's [SynthID Detector](https://synthid.com).

## Status

Version 0.2, December 2026. It knows three patterns: two from Google and one from OpenAI. The
thresholds are calibrated so that, under each of ten test conditions, at most 1% of 1,150 real
photos and 1% of images from generators without SynthID are flagged (screenshots of apps are the
exception, up to 7%). On 3,403 held-out images it never saw, it stays within that budget, but finds
only 65% of Nano Banana images, against the 95% I aim for. Square and near-square images at
Google's own sizes are found in 96 to 97% of cases, also after a crop, a resize or a screenshot;
wide or very large images, JPEG 75, and images already resized and saved as JPEG elsewhere are
mostly missed. See [docs/RESULTS.md](docs/RESULTS.md).

## What it detects

SynthID is Google DeepMind's watermark. Google uses it in Gemini, Nano Banana and Imagen, and since
2026 OpenAI and other companies use it too. Each company's images (and each generation of models)
carry a different fixed pattern, so the detector keeps one pattern per watermark it knows:

| Pattern | Company | Models |
|---|---|---|
| `google-b` | Google | Nano Banana, Nano Banana 2, Nano Banana Pro; Imagen 4 where watermarked |
| `google-a` | Google | Gemini 2.0 Flash; Imagen 3 where watermarked |
| `openai-a` | OpenAI | gpt-image-2, gpt-image-2.5 |

Not covered yet: Nano Banana 3 (no public image set so far), and video, audio and text. When a new
pattern appears, about 200 public images are enough to add it ([docs/PATTERNS.md](docs/PATTERNS.md)).

## Getting started

Python 3.11 or later. The package depends only on NumPy, Pillow and SciPy, and ships its pattern
files (about 19 MB).

```bash
pip install git+https://github.com/ArthurWarlop/SynthID-AI-Watermark-Detector
synthid-detector check photo.jpg
```

```
photo.jpg: pattern found: google-b (Google; PCE 624, z 5.7)
```

Add `-v` for every pattern's score, `--json` for machine-readable output, and `--no-search` to skip
the scale search (faster, but it misses crops and screenshots). The exit code is 2 when a pattern
is found. From Python:

```python
from synthid_detector import detect

result = detect("photo.jpg")
print(result.detected, result.pattern, result.company)
```

A check takes about 1 to 5 seconds on a laptop CPU: images with a pattern stop early, images
without one go through the whole search.

## How it works

1. **Same frame for every image.** The image is stretched to 1024 x 1024. SynthID's pattern scales
   with the image, so a 2048 px original and its 1024 px copy line up, and so does a non-square
   image once stretched.
2. **Fine noise only.** The detector subtracts a blurred copy of the image, which removes most of
   the picture and keeps the fine noise where the watermark lives, mostly in the colour channels.
3. **Compare with each known pattern.** Each pattern is the average noise of hundreds to thousands
   of watermarked images: content averages away and the fixed part of the watermark remains. The
   detector correlates the image's noise with each pattern at every position (phase-only
   correlation, scored by the peak-to-correlation energy, PCE) and over a range of scales, which
   covers crops, resizes and screenshot borders.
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

## Results

Detection rates by model and condition, and false-positive rates on real photos and on
generators without SynthID, are in [docs/RESULTS.md](docs/RESULTS.md). Google's own detector
agreed with this one on 9 of the 9 Google and control images checked so far.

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

## Contributing

New patterns are welcome when they are learned from public images, with their source and licence
recorded in [docs/PATTERNS.md](docs/PATTERNS.md). Run `uv sync` and `uv run pytest` before a pull
request.

## Licence

Apache-2.0 ([LICENSE](LICENSE)). Pattern sources and their licences are in
[docs/PATTERNS.md](docs/PATTERNS.md). It grew out of [MPAID](https://github.com/ArthurWarlop/mpaid),
an open, local-first AI-image detector.
