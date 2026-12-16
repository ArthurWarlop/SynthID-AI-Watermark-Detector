# Results

Every number here says what it was measured on. Rates are shares of images flagged, with 95%
Wilson intervals in brackets.

## Status

These are **design numbers**: the thresholds are set on the same real photos the false-positive
rates are reported on, and the watermarked images come from the same sources the patterns were
learned from (other prompts, never the same images). The final test has not been run yet. It will
score the frozen detector once on sources that played no part in building it: Qwen-Image-Bench's
Nano Banana and Imagen 4 images, and MPAID's validation split.

Five conditions: the image as is; a crop keeping 60 to 95% of each side; JPEG quality 75 (4:2:0);
half size; and a screenshot (rescaled by 0.6 to 1.4, with a border of 8 to 40 px on top, saved as
PNG). Every image is tested under each.

## Design set

Thresholds are chosen by a fixed rule: under every condition, at most 1% of the real photos may be
flagged; among the threshold pairs that meet it, the one with the best mean detection rate is kept
(`scripts/calibrate.py`).

Real photos: 1,160 centre crops of 1024 px from RAISE, DOCCI, SCMI30, AIGI-26, LAION, RRDataset,
NTIRE and RICO (app screenshots), plus 150 full-size, non-square photos from RAISE, SCMI30 and
RRDataset. "Other" means FLUX.2 and Qwen-Image-2.1, generators without SynthID.

<!-- RESULTS:START -->
Calibration is running; this table is filled in by `scripts/calibrate.py --write`.
<!-- RESULTS:END -->

## Check against Google's detector

To check that the patterns are the watermark and not a trait of the generators, I uploaded images
by hand to Google's SynthID Detector (synthid.com). My predictions were written down and their
hash published before any upload. The images hold pixels only, with no metadata, so the portal's
answer reflects the watermark alone.

| Images | My detector | Google's detector |
|---|---|---|
| Imagen 4 (T2I-CoReBench) with `google-b`, 2 | found | SynthID detected (2 of 2) |
| Imagen 3 (So-Fake) with `google-a`, 2 | found | SynthID detected (2 of 2) |
| Gemini 2.0 Flash with `google-a`, 1 | found | SynthID detected (1 of 1) |
| Imagen 4 (So-Fake, Treasure) without a pattern, 2 | not found | not detected (2 of 2) |
| FLUX.2 and Qwen-Image-2.1, 2 | not found | not detected (2 of 2) |
| OpenAI gpt-image-2, 1 | not found (prototype had no OpenAI pattern yet) | SynthID detected |

On Google's images and the controls, the two detectors agree on 9 of 9 (95% interval 70 to 100%).
The OpenAI image led to the `openai-a` pattern, which now finds it. The remaining 30 images of the
check are being uploaded within the portal's daily quota.

## OpenAI

Pattern learned from 200 gpt-image-2 images (synthid-research-2026, ids 1 and 2 modulo 4), tested
on other prompts (ids 3 modulo 4). Threshold: 99th percentile of 500 images without SynthID (300
real crops, 100 FLUX.2, 100 Qwen-Image-2.1), unmodified images only.

| Images | n | Found by `openai-a` (RGB, half resolution) |
|---|---:|---:|
| gpt-image-2, other prompts | 100 | 92% |
| gpt-image-2.5 (two variants) | 20 | 100% at full resolution |
| Nano Banana | 100 | 0% |

141 real photos cut to 1254 px, the size of gpt-image-2 files, and resized the same way, give no
match: the pattern is not a resizing artefact.
