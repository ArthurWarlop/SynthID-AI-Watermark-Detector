# Results

Every number here says what it was measured on. Rates are shares of images flagged, with 95%
Wilson intervals in brackets.

## Status

Version 0.4. These are **design numbers**: the thresholds are set on the same unwatermarked
images the false-positive rates are reported on, and the watermarked images come from the same
sources the patterns were learned from (other prompts, never the same images), or, for the wide
Nano Banana Pro rows, from the set used to find what versions 0.3 and 0.4 change. Three held-out
tests are below: version 0.1 on Qwen-Image-Bench, version 0.2 on 3,403 images from other public
datasets, and version 0.4 on 940 images. None reaches a level. Version 0.3 was only scored beside
version 0.4, on the watermarked images of that last test.

Five edits: none (the image as is); a crop keeping 60 to 95% of each side; JPEG quality 75
(4:2:0); half size; and a screenshot (rescaled by 0.6 to 1.4, with a border of 8 to 40 px on top,
saved as PNG). Each edit is tested twice: on the image as the generator made it, and, marked
`src95+`, on the image first saved as JPEG at quality 95 with 4:2:0 chroma, the setting Gemini
uses for the images it serves. Every image is tested under all ten conditions.

## Design set

Thresholds are chosen by a fixed rule (`scripts/calibrate.py`): each pattern's PCE and the JPEG
statistic get an equal share of the budget, and the shares are as large as they can be while, under
every condition, at most 1% of the real photos and at most 1% of the other generators' images are
flagged. Version 0.1 counted the real photos only; with version 0.2 that rule flagged 2% of the
other generators' images after JPEG 75, so they count too. The change costs Nano Banana at most one
point. Version 0.3 adds 420 negatives cropped to its new sizes (below), and the same rule then
lowers google-a's threshold from 47.5 to 45.5, google-b's from 47 to 46.5 and the JPEG statistic's
from 4.1 to 3.95. With the changes of version 0.4 the rule moves only the JPEG statistic's, from
3.95 to 4.05.

Real photos: 1,000 centre crops of 1024 px from RAISE, DOCCI, SCMI30, AIGI-26, LAION, RRDataset,
NTIRE and RICO (app screenshots), plus 150 full-size, non-square photos from RAISE, SCMI30 and
RRDataset. "Other" means FLUX.2 and Qwen-Image-2.1, generators without SynthID. Added in version
0.3, the rows marked "wide": 300 real photos (75 each from OpenFake's real images, SCMI30, RAISE
and Community Forensics) and 120 images from other generators (20 each from Z-Image-Turbo,
Midjourney 7, Illustrious, Firefly Image 3, FLUX.2 Klein and Seedream 5.0), centre-cropped to
exactly one of the sizes version 0.3 adds. At those sizes an image is searched unscaled, so these
are the false positives the new sizes could add.

The wide Nano Banana Pro rows come from [kaupane/nano-banana-pro-gen](https://huggingface.co/datasets/kaupane/nano-banana-pro-gen)
(revision `5c61390`; its card states no licence, and no image of it is redistributed). Its images
are split in two halves by a hash of their row. 537 images of the first half build
`google-b-wide` (version 0.4); these rows are 252 images of the second half, which only measures. They are stored PNG (213) or JPEG (39) as the dataset has them.

<!-- RESULTS:START -->
Thresholds: PCE above google-a 45.5, google-b 46.5, openai-a 74.5; or JPEG z > 4.05.

| Images | Kind | n | none | crop | jpeg75 | half | screenshot | src95+none | src95+crop | src95+jpeg75 | src95+half | src95+screenshot |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Gemini 2.0 Flash (T2I-CoReBench) | watermarked | 60 | 98.3% [91.1, 99.7] | 98.3% [91.1, 99.7] | 6.7% [2.6, 15.9] | 98.2% [90.7, 99.7] | 91.7% [81.9, 96.4] | 20.0% [11.8, 31.8] | 0.0% [0.0, 6.0] | 10.0% [4.7, 20.1] | 10.5% [4.9, 21.1] | 0.0% [0.0, 6.0] |
| Gemini 3.1 Flash Image 2048 px (synthid-research) | watermarked | 60 | 98.3% [91.1, 99.7] | 96.7% [88.6, 99.1] | 91.7% [81.9, 96.4] | 98.3% [91.1, 99.7] | 98.3% [91.1, 99.7] | 98.3% [91.1, 99.7] | 91.7% [81.9, 96.4] | 86.7% [75.8, 93.1] | 98.3% [91.1, 99.7] | 98.3% [91.1, 99.7] |
| Imagen 3 (So-Fake) | watermarked | 90 | 66.7% [56.4, 75.5] | 60.0% [49.7, 69.5] | 2.2% [0.6, 7.7] | 66.7% [56.4, 75.5] | 66.7% [56.4, 75.5] | 26.7% [18.6, 36.6] | 0.0% [0.0, 4.1] | 2.2% [0.6, 7.7] | 11.1% [6.1, 19.3] | 16.7% [10.4, 25.7] |
| Nano Banana 2/Pro (T2I-CoReBench) | watermarked | 100 | 100.0% [96.3, 100.0] | 100.0% [96.3, 100.0] | 93.0% [86.3, 96.6] | 100.0% [96.3, 100.0] | 100.0% [96.3, 100.0] | 97.0% [91.5, 99.0] | 87.0% [79.0, 92.2] | 90.0% [82.6, 94.5] | 97.0% [91.5, 99.0] | 94.0% [87.5, 97.2] |
| Nano Banana Pro 1408 x 768 PNG (kaupane) | watermarked | 150 | 100.0% [97.5, 100.0] | 100.0% [97.5, 100.0] | 91.3% [85.7, 94.9] | 100.0% [97.5, 100.0] | 100.0% [97.5, 100.0] | 100.0% [97.5, 100.0] | 91.3% [85.7, 94.9] | 89.3% [83.4, 93.3] | 96.7% [92.4, 98.6] | 96.7% [92.4, 98.6] |
| Nano Banana Pro stored as JPEG (kaupane) | watermarked | 39 | 87.2% [73.3, 94.4] | 10.3% [4.1, 23.6] | 74.4% [58.9, 85.4] | 51.3% [36.2, 66.1] | 30.8% [18.6, 46.4] | 84.6% [70.3, 92.8] | 10.3% [4.1, 23.6] | 74.4% [58.9, 85.4] | 33.3% [20.6, 49.0] | 30.8% [18.6, 46.4] |
| Nano Banana Pro, other sizes, PNG (kaupane) | watermarked | 63 | 100.0% [94.3, 100.0] | 100.0% [94.3, 100.0] | 57.1% [44.9, 68.6] | 100.0% [94.3, 100.0] | 100.0% [94.3, 100.0] | 98.4% [91.5, 99.7] | 60.3% [48.0, 71.5] | 50.8% [38.8, 62.7] | 88.9% [78.8, 94.5] | 88.9% [78.8, 94.5] |
| OpenAI gpt-image-2 (synthid-research) | watermarked | 100 | 89.0% [81.4, 93.7] | 84.0% [75.6, 89.9] | 85.0% [76.7, 90.7] | 89.0% [81.4, 93.7] | 88.0% [80.2, 93.0] | 88.0% [80.2, 93.0] | 84.0% [75.6, 89.9] | 85.0% [76.7, 90.7] | 88.0% [80.2, 93.0] | 88.0% [80.2, 93.0] |
| flux.2 (not SynthID) | other | 100 | 0.0% [0.0, 3.7] | 0.0% [0.0, 3.7] | 1.0% [0.2, 5.4] | 0.0% [0.0, 3.7] | 1.0% [0.2, 5.4] | 0.0% [0.0, 3.7] | 1.0% [0.2, 5.4] | 0.0% [0.0, 3.7] | 0.0% [0.0, 3.7] | 2.0% [0.6, 7.0] |
| qwen-image-2.1 (not SynthID) | other | 100 | 0.0% [0.0, 3.7] | 0.0% [0.0, 3.7] | 2.0% [0.6, 7.0] | 0.0% [0.0, 3.7] | 0.0% [0.0, 3.7] | 0.0% [0.0, 3.7] | 0.0% [0.0, 3.7] | 1.0% [0.2, 5.4] | 1.0% [0.2, 5.4] | 1.0% [0.2, 5.4] |
| wide firefly-image-3 | other | 20 | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] |
| wide flux.2-klein-9b | other | 20 | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] |
| wide illustrious | other | 20 | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 5.0% [0.9, 23.6] | 0.0% [0.0, 16.1] | 5.0% [0.9, 23.6] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] |
| wide midjourney-7 | other | 20 | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 5.0% [0.9, 23.6] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] |
| wide seedream-5.0 | other | 20 | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] |
| wide z-image-turbo | other | 20 | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 5.0% [0.9, 23.6] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] | 0.0% [0.0, 16.1] |
| real aigi | real | 130 | 0.0% [0.0, 2.9] | 0.0% [0.0, 2.9] | 0.8% [0.1, 4.2] | 0.0% [0.0, 2.9] | 0.0% [0.0, 2.9] | 0.0% [0.0, 2.9] | 0.0% [0.0, 2.9] | 0.0% [0.0, 2.9] | 0.8% [0.1, 4.2] | 0.0% [0.0, 2.9] |
| real docci | real | 130 | 0.8% [0.1, 4.2] | 0.0% [0.0, 2.9] | 0.8% [0.1, 4.2] | 0.8% [0.1, 4.2] | 0.0% [0.0, 2.9] | 1.5% [0.4, 5.4] | 0.8% [0.1, 4.2] | 0.8% [0.1, 4.2] | 0.0% [0.0, 2.9] | 0.0% [0.0, 2.9] |
| real full-size raise-1k | real | 50 | 0.0% [0.0, 7.1] | 0.0% [0.0, 7.1] | 0.0% [0.0, 7.1] | 0.0% [0.0, 7.1] | 0.0% [0.0, 7.1] | 0.0% [0.0, 7.1] | 2.0% [0.4, 10.5] | 0.0% [0.0, 7.1] | 0.0% [0.0, 7.1] | 0.0% [0.0, 7.1] |
| real full-size rrdataset | real | 50 | 0.0% [0.0, 7.1] | 0.0% [0.0, 7.1] | 0.0% [0.0, 7.1] | 0.0% [0.0, 7.1] | 0.0% [0.0, 7.1] | 0.0% [0.0, 7.1] | 0.0% [0.0, 7.1] | 0.0% [0.0, 7.1] | 0.0% [0.0, 7.1] | 0.0% [0.0, 7.1] |
| real full-size scmi30-iitrpr | real | 50 | 0.0% [0.0, 7.1] | 2.0% [0.4, 10.5] | 2.0% [0.4, 10.5] | 0.0% [0.0, 7.1] | 0.0% [0.0, 7.1] | 2.0% [0.4, 10.5] | 0.0% [0.0, 7.1] | 0.0% [0.0, 7.1] | 0.0% [0.0, 7.1] | 0.0% [0.0, 7.1] |
| real laion | real | 130 | 0.8% [0.1, 4.2] | 0.8% [0.1, 4.2] | 0.8% [0.1, 4.2] | 0.0% [0.0, 2.9] | 0.0% [0.0, 2.9] | 1.5% [0.4, 5.4] | 0.0% [0.0, 2.9] | 1.5% [0.4, 5.4] | 0.0% [0.0, 2.9] | 0.8% [0.1, 4.2] |
| real ntire | real | 130 | 0.0% [0.0, 2.9] | 0.0% [0.0, 2.9] | 1.5% [0.4, 5.4] | 0.0% [0.0, 2.9] | 0.8% [0.1, 4.2] | 0.0% [0.0, 2.9] | 0.0% [0.0, 2.9] | 0.0% [0.0, 2.9] | 0.8% [0.1, 4.2] | 0.0% [0.0, 2.9] |
| real raise | real | 150 | 0.0% [0.0, 2.5] | 1.3% [0.4, 4.7] | 0.0% [0.0, 2.5] | 0.0% [0.0, 2.5] | 0.0% [0.0, 2.5] | 0.0% [0.0, 2.5] | 0.0% [0.0, 2.5] | 0.0% [0.0, 2.5] | 0.7% [0.1, 3.7] | 0.0% [0.0, 2.5] |
| real rico | real | 70 | 5.7% [2.2, 13.8] | 5.7% [2.2, 13.8] | 2.9% [0.8, 9.8] | 2.9% [0.8, 9.8] | 5.7% [2.2, 13.8] | 2.9% [0.8, 9.8] | 5.7% [2.2, 13.8] | 4.3% [1.5, 11.9] | 10.0% [4.9, 19.2] | 4.3% [1.5, 11.9] |
| real rrd | real | 130 | 0.8% [0.1, 4.2] | 0.8% [0.1, 4.2] | 0.0% [0.0, 2.9] | 0.0% [0.0, 2.9] | 1.5% [0.4, 5.4] | 1.5% [0.4, 5.4] | 0.8% [0.1, 4.2] | 0.0% [0.0, 2.9] | 0.0% [0.0, 2.9] | 0.8% [0.1, 4.2] |
| real scmi30 | real | 130 | 0.0% [0.0, 2.9] | 0.0% [0.0, 2.9] | 0.8% [0.1, 4.2] | 0.0% [0.0, 2.9] | 0.8% [0.1, 4.2] | 0.0% [0.0, 2.9] | 0.8% [0.1, 4.2] | 0.8% [0.1, 4.2] | 0.0% [0.0, 2.9] | 0.0% [0.0, 2.9] |
| wide community-forensics-eval | real | 75 | 1.3% [0.2, 7.2] | 0.0% [0.0, 4.9] | 2.7% [0.7, 9.2] | 0.0% [0.0, 4.9] | 0.0% [0.0, 4.9] | 1.3% [0.2, 7.2] | 0.0% [0.0, 4.9] | 1.3% [0.2, 7.2] | 0.0% [0.0, 4.9] | 1.3% [0.2, 7.2] |
| wide openfake-core-v2 | real | 75 | 0.0% [0.0, 4.9] | 0.0% [0.0, 4.9] | 0.0% [0.0, 4.9] | 0.0% [0.0, 4.9] | 0.0% [0.0, 4.9] | 0.0% [0.0, 4.9] | 0.0% [0.0, 4.9] | 0.0% [0.0, 4.9] | 0.0% [0.0, 4.9] | 0.0% [0.0, 4.9] |
| wide raise-1k | real | 75 | 1.3% [0.2, 7.2] | 1.3% [0.2, 7.2] | 1.3% [0.2, 7.2] | 1.3% [0.2, 7.2] | 0.0% [0.0, 4.9] | 1.3% [0.2, 7.2] | 0.0% [0.0, 4.9] | 1.3% [0.2, 7.2] | 1.3% [0.2, 7.2] | 0.0% [0.0, 4.9] |
| wide scmi30-iitrpr | real | 75 | 0.0% [0.0, 4.9] | 0.0% [0.0, 4.9] | 0.0% [0.0, 4.9] | 0.0% [0.0, 4.9] | 0.0% [0.0, 4.9] | 0.0% [0.0, 4.9] | 1.3% [0.2, 7.2] | 0.0% [0.0, 4.9] | 0.0% [0.0, 4.9] | 0.0% [0.0, 4.9] |
| **all real** | real | 1450 | 0.6% [0.3, 1.2] | 0.7% [0.4, 1.3] | 0.8% [0.5, 1.4] | 0.3% [0.1, 0.7] | 0.6% [0.3, 1.1] | 0.8% [0.4, 1.4] | 0.6% [0.3, 1.2] | 0.6% [0.3, 1.2] | 0.8% [0.4, 1.4] | 0.4% [0.2, 0.9] |
| **all other** | other | 320 | 0.0% [0.0, 1.2] | 0.0% [0.0, 1.2] | 0.9% [0.3, 2.7] | 0.6% [0.2, 2.2] | 0.3% [0.1, 1.7] | 0.3% [0.1, 1.7] | 0.3% [0.1, 1.7] | 0.6% [0.2, 2.2] | 0.3% [0.1, 1.7] | 0.9% [0.3, 2.7] |
<!-- RESULTS:END -->

What the table shows:

- **Nano Banana 2 and Pro, and Gemini 3.1 Flash Image,** are found in at least 87% of images
  under every condition, including images first stored as JPEG and then cropped, recompressed or
  screenshotted. Version 0.1 lost most of those on the held-out set (3% after a crop); version 0.2
  searches the sizes Google generates at, where a crop keeps the pattern unshifted, and puts a
  screenshot back to its original size before scoring.
- **Wide Nano Banana Pro images** (1408 x 768, 1376 x 768, 1584 x 672 and others) are found as
  generated, cropped, halved and screenshotted in all PNGs. After JPEG 75, 91% are found at
  1408 x 768 and 57% at the other sizes (version 0.3: 18% and 14%). The images the dataset stores
  as JPEG are found in 87% of cases as they are (38%), but rarely after a crop (10%). **These gains
  hold for this source only:** see the held-out test of version 0.4.
- **OpenAI gpt-image-2** is found in 84 to 89% under every condition.
- **Gemini 2.0 Flash** survives crops, resizing and screenshots (92 to 98%) but not JPEG (at most
  20%): its pattern has no usable JPEG statistic yet.
- **So-Fake's Imagen 3** set stays at about 65% because about a third of its images carry no
  pattern at all (the portal check agrees); JPEG removes most of the rest.
- **App screenshots (RICO)** are the one real source well above 1%: 3 to 10% are flagged. Flat
  interfaces with repeated elements correlate with the patterns more than photos do. Treat a hit
  on a screenshot of an app or a web page with extra care.

## Held-out test of version 0.4 (2027-01-01): no level reached

The detector at commit `3323d45` (version 0.4.0), frozen, scored once on 940 images. The protocol
was fixed before any image was scored
([PROTOCOLS.md](PROTOCOLS.md#version-04-fixed-2027-01-01-1254-utc)). The 528 watermarked images
come from [SaunakSS/nano-banana-synthetic-images-1500](https://huggingface.co/datasets/SaunakSS/nano-banana-synthetic-images-1500),
which I had not used before. Its card says they are all Nano Banana, not which version.

| Images | n | none | crop | jpeg75 | half | screenshot | src95+none | src95+crop | src95+jpeg75 | src95+half | src95+screenshot |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Watermarked, pooled** | 528 | 68.8% [64.7, 72.6] | 50.2% [45.9, 54.4] | 23.1% [19.7, 26.9] | 69.7% [65.6, 73.5] | 59.3% [55.0, 63.4] | 39.6% [35.5, 43.8] | 11.2% [8.8, 14.1] | 23.1% [19.7, 26.9] | 39.8% [35.7, 44.0] | 22.9% [19.5, 26.7] |
| Wide PNG (1408 x 768, 1376 x 768) | 132 | 95.5% [90.4, 97.9] | 87.9% [81.2, 92.4] | 21.2% [15.1, 28.9] | 92.4% [86.6, 95.8] | 93.9% [88.5, 96.9] | 47.7% [39.4, 56.2] | 15.2% [10.0, 22.2] | 16.7% [11.3, 23.9] | 40.9% [32.9, 49.4] | 28.0% [21.1, 36.2] |
| Wide JPEG (1376 x 768) | 150 | 86.0% [79.5, 90.7] | 83.3% [76.6, 88.4] | 5.3% [2.7, 10.2] | 85.3% [78.8, 90.1] | 85.3% [78.8, 90.1] | 24.0% [17.9, 31.4] | 7.3% [4.1, 12.7] | 8.0% [4.6, 13.5] | 25.3% [19.0, 32.8] | 19.3% [13.8, 26.4] |
| Square JPEG (1024 x 1024) | 150 | 66.0% [58.1, 73.1] | 14.7% [9.9, 21.2] | 54.0% [46.0, 61.8] | 72.0% [64.3, 78.6] | 37.3% [30.0, 45.3] | 69.3% [61.5, 76.2] | 18.0% [12.7, 24.9] | 56.7% [48.7, 64.3] | 74.7% [67.2, 81.0] | 36.0% [28.8, 43.9] |
| Other sizes (most 1024 x 559 JPEG) | 96 | 9.4% [5.0, 16.9] | 2.1% [0.6, 7.3] | 5.2% [2.2, 11.6] | 10.4% [5.8, 18.1] | 5.2% [2.2, 11.6] | 6.2% [2.9, 13.0] | 1.0% [0.2, 5.7] | 3.1% [1.1, 8.8] | 6.2% [2.9, 13.0] | 1.0% [0.2, 5.7] |
| Real photos, cropped wide | 300 | 0.0% [0.0, 1.3] | 0.3% [0.1, 1.9] | 0.3% [0.1, 1.9] | 0.0% [0.0, 1.3] | 1.0% [0.3, 2.9] | 0.0% [0.0, 1.3] | 0.0% [0.0, 1.3] | 0.3% [0.1, 1.9] | 0.0% [0.0, 1.3] | 0.3% [0.1, 1.9] |
| Other generators, cropped wide | 112 | 0.0% [0.0, 3.3] | 0.9% [0.2, 4.9] | 0.0% [0.0, 3.3] | 0.0% [0.0, 3.3] | 0.0% [0.0, 3.3] | 1.8% [0.5, 6.3] | 0.0% [0.0, 3.3] | 0.0% [0.0, 3.3] | 0.0% [0.0, 3.3] | 0.0% [0.0, 3.3] |

The same watermarked images with version 0.3:

| Images | n | none | crop | jpeg75 | half | screenshot | src95+none | src95+crop | src95+jpeg75 | src95+half | src95+screenshot |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Watermarked, pooled** | 528 | 68.4% [64.3, 72.2] | 49.4% [45.2, 53.7] | 20.5% [17.2, 24.1] | 69.3% [65.3, 73.1] | 58.1% [53.9, 62.3] | 39.6% [35.5, 43.8] | 11.6% [9.1, 14.6] | 19.7% [16.5, 23.3] | 42.4% [38.3, 46.7] | 23.3% [19.9, 27.1] |
| Wide PNG (1408 x 768, 1376 x 768) | 132 | 93.2% [87.5, 96.4] | 85.6% [78.6, 90.6] | 6.8% [3.6, 12.5] | 91.7% [85.7, 95.3] | 91.7% [85.7, 95.3] | 40.9% [32.9, 49.4] | 15.2% [10.0, 22.2] | 3.8% [1.6, 8.6] | 40.9% [32.9, 49.4] | 28.0% [21.1, 36.2] |
| Wide JPEG (1376 x 768) | 150 | 84.7% [78.0, 89.6] | 82.7% [75.8, 87.9] | 3.3% [1.4, 7.6] | 84.0% [77.3, 89.0] | 84.0% [77.3, 89.0] | 28.0% [21.4, 35.7] | 8.7% [5.1, 14.3] | 3.3% [1.4, 7.6] | 30.7% [23.8, 38.5] | 20.0% [14.4, 27.1] |
| Square JPEG (1024 x 1024) | 150 | 67.3% [59.5, 74.3] | 14.7% [9.9, 21.2] | 58.7% [50.7, 66.2] | 72.7% [65.0, 79.2] | 36.7% [29.4, 44.6] | 71.3% [63.6, 78.0] | 18.0% [12.7, 24.9] | 60.0% [52.0, 67.5] | 77.3% [70.0, 83.3] | 36.0% [28.8, 43.9] |
| Other sizes (most 1024 x 559 JPEG) | 96 | 10.4% [5.8, 18.1] | 2.1% [0.6, 7.3] | 6.2% [2.9, 13.0] | 10.4% [5.8, 18.1] | 5.2% [2.2, 11.6] | 6.2% [2.9, 13.0] | 1.0% [0.2, 5.7] | 4.2% [1.6, 10.2] | 8.3% [4.3, 15.6] | 2.1% [0.6, 7.3] |

- **No level is reached.** 68.8% of the unmodified images are found, against 95%, and 23.1% after
  JPEG 75, against 80%.
- **The gain at JPEG 75 is small here.** Pooled, it goes from 20.5% to 23.1% (31 images gained, 17
  lost), which is at the edge of chance (sign test, p = 0.06). On wide PNGs it goes from 6.8% to
  21.2% (24 images gained, 5 lost), far from the 91% of the design set. On wide images already
  stored as JPEG it goes from 3.3% to 5.3%, which is within chance (7 gained, 4 lost).
- **One condition gets worse:** saved as JPEG 95 and then halved, from 42.4% to 39.8% (3 gained, 17
  lost, p = 0.003).
- **Square JPEGs lose a little:** 7 of 150 at JPEG 75 and 2 as stored, because the JPEG threshold
  rose from 3.95 to 4.05. None is gained, as square images are searched as before.
- **False positives:** at most 1.0% of the real photos (3 of 300, screenshot). At most 1.8% of the
  other generators' images (2 of 112, after JPEG 95), which is above the 1% target, though the
  interval is wide [0.5, 6.3].
- **Found well:** wide files as stored (86 to 95%), and the same files cropped, halved or
  screenshotted (83 to 94%). **Mostly missed:** the 1024 x 559 JPEGs (the bulk of "other sizes"),
  and square JPEGs after a crop.

**Why the design result did not carry over.** After the scoring, and with nothing changed in the
detector, I averaged 119 of the wide PNGs and compared the average with the pattern, next to 119
Pro images of the same size from the design source:

| Average of 119 PNGs, 1408 x 768 | Match with the stretched part (PCE) | Match with the fixed part (PCE) | Strength relative to `google-b-wide` |
|---|---:|---:|---:|
| Design source (kaupane, second half) | 74,471 | 39,566 | 0.90 |
| Held-out set (SaunakSS) | 29,377 | 31 (no match) | 0.24 |

The held-out images carry the stretched part at about a quarter of the strength, and no trace of
the fixed part. The fixed part gives version 0.4 most of its gain, so the gain is limited to images
that have it: those of Nano Banana 2 and Pro in the two sources I learned from. It also means the
fixed part may belong to those models rather than to the watermark. I can't tell which from public
images.

This set has now been seen. A later version needs another one.

## Version 0.4 (2027-01-01): JPEG on wide images

Version 0.3 found over 90% of square images of the design set after JPEG 75 and only 18% of wide
ones, although the pattern itself is there. Two things explain it, both visible in averages over
the first half of kaupane:

- **The pattern has a part that does not stretch.** The JPEG average of 1408 x 768 images matches
  the square one both stretched to the frame (RGB: PCE 715) and laid on it pixel for pixel from the
  top-left corner (PCE 2,772). Version 0.3 only used the stretched match.
- **Stretching moves JPEG's block grid.** A wide JPEG stretched to 1024 x 1024 no longer has its
  8 x 8 blocks where the filter expects them.

So version 0.4 reads the JPEG statistic of an image that is not square on the image's own pixels,
with a filter that holds both parts, taken from the square averages and from new ones at
1408 x 768 (`google-b-wide.npz`). Square images are searched as before.

Found after JPEG 75 by the JPEG statistic alone, on 200 images of 1408 x 768 and 63 of other wide
sizes from the second half of kaupane, at version 0.3's threshold (3.95):

| Variant | 1408 x 768 | Other wide sizes |
|---|---:|---:|
| Version 0.3 | 17% | 13% |
| Square filter, stretched, on the image's own pixels | 28% | 16% |
| The same, with the noise measured at 1408 x 768 | 27% | not measured |
| Filter learned at 1408 x 768 only | 84 to 86% | 11% |
| Square filter in both places | 53% | 46% |
| The two parts separated with the help of 2048 px averages | 43% | 38% |
| The two parts separated by least squares | 85% | 8% |
| **Both averages in both places (version 0.4)** | **92%** | **60%** |

At version 0.4's own threshold (4.05) and on the design set's images, that is the 91% and 57% of the
table above.

Using both places for the clean-image search as well made the other wide sizes worse (cropped after
JPEG 95: 57% to 44%), so that search uses the stretched placement only. That choice was made on the
first half and checked once on the second.

## Version 0.3 (2026-12-18): Nano Banana 2 and Pro sizes

The held-out test of version 0.2 found only 23% of Treasure's 1408 x 768 Nano Banana Pro images.
Every watermarked image of the design set was square, so I looked at wide Pro images from another
public set, kaupane/nano-banana-pro-gen (1,250 images, split in two halves by a hash of the row).

- **The pattern is where the detector already looks.** Averaged over 537 PNGs of one half at
  1408 x 768, the pattern matches the square google-b pattern stretched to the frame (PCE 175,576
  at zero shift), and no unstretched, cropped, tiled or other rescaled version of it (PCE 18 to
  44,470, all far lower).
- **Version 0.2 already finds wide originals.** On the other half, it found 491 of 491 PNGs at
  1408 x 768 as they are. Treasure's copies of the same size must have been changed somewhere on
  the way; I can't tell how without looking at the held-out set again, and I won't.
- **What was missing were the sizes.** The unscaled search, which is what keeps a crop's pattern
  in place, only knew the first Nano Banana's sizes. Nano Banana 2 and Pro generate at others
  (Google's image generation documentation lists 1376 x 768, 1584 x 672, 1264 x 848 and more at
  1K). Version 0.3 adds them, and 1408 x 768, the 16:9 size found in public Pro sets. On 1408 x
  768 Pro images saved as JPEG 95 and then cropped, 38.0% [30.6, 46.0] were found with version 0.2
  and 65.3% [57.4, 72.5] with version 0.3 (n = 150, at each version's thresholds). No other
  watermarked row of the design set loses an image, and every condition stays within 1% false
  positives on real photos and on other generators.

Not covered: 2K and 4K Pro images (kaupane has none), and a held-out test of version 0.3.

## Held-out test of version 0.2 (2026-12-18): no level reached

The detector at commit `ff31ec9` (version 0.2.0), frozen, scored once on 3,403 images from public
datasets. The protocol was fixed before any image was scored
([PROTOCOLS.md](PROTOCOLS.md#version-02-fixed-2026-12-17-1321-utc)).
None of these images played a part in building or calibrating the detector. Images are tested as
stored; `src95+` conditions are first saved as JPEG at quality 95.

| Images | n | none | crop | jpeg75 | half | screenshot | src95+crop | src95+screenshot |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Nano Banana, pooled** | 1,025 | 64.9% [61.9, 67.7] | 50.9% [47.9, 54.0] | 19.7% [17.4, 22.3] | 63.8% [60.8, 66.7] | 58.2% [55.2, 61.2] | 25.2% [22.6, 27.9] | 42.6% [39.6, 45.7] |
| Nano Banana, Treasure, unversioned folder (PNG) | 405 | 97.0% [94.9, 98.3] | 96.0% [93.7, 97.6] | 14.3% [11.2, 18.1] | 96.8% [94.6, 98.1] | 97.0% [94.9, 98.3] | 40.2% [35.6, 45.1] | 63.5% [58.7, 68.0] |
| Nano Banana, Treasure, Pro folder (PNG) | 376 | 50.8% [45.8, 55.8] | 14.9% [11.7, 18.8] | 27.4% [23.1, 32.1] | 48.9% [43.9, 54.0] | 33.8% [29.2, 38.7] | 13.6% [10.5, 17.4] | 33.0% [28.4, 37.9] |
| Nano Banana, So-Fake | 63 | 96.8% [89.1, 99.1] | 92.1% [82.7, 96.6] | 42.9% [31.4, 55.1] | 93.7% [84.8, 97.5] | 93.7% [84.8, 97.5] | 46.0% [34.3, 58.2] | 63.5% [51.1, 74.3] |
| Nano Banana, OpenFake (mostly JPEG) | 181 | 11.0% [7.3, 16.5] | 10.5% [6.8, 15.8] | 7.7% [4.7, 12.6] | 10.5% [6.8, 15.8] | 9.9% [6.4, 15.2] | 8.3% [5.1, 13.2] | 8.8% [5.5, 13.9] |
| Imagen, Treasure (Imagen 4) | 246 | 0.0% [0.0, 1.5] | 0.4% [0.1, 2.3] | 0.0% [0.0, 1.5] | 0.0% [0.0, 1.5] | 0.0% [0.0, 1.5] | 0.4% [0.1, 2.3] | 0.0% [0.0, 1.5] |
| Imagen, So-Fake | 81 | 38.3% [28.4, 49.2] | 33.3% [24.0, 44.1] | 4.9% [1.9, 12.0] | 38.3% [28.4, 49.2] | 38.3% [28.4, 49.2] | 2.5% [0.7, 8.6] | 4.9% [1.9, 12.0] |
| Imagen, Community Forensics | 61 | 0.0% [0.0, 5.9] | 0.0% [0.0, 5.9] | 3.3% [0.9, 11.2] | 1.6% [0.3, 8.7] | 1.6% [0.3, 8.7] | 0.0% [0.0, 5.9] | 1.6% [0.3, 8.7] |
| gpt-image, Treasure | 150 | 0.7% [0.1, 3.7] | 0.0% [0.0, 2.5] | 0.0% [0.0, 2.5] | 0.0% [0.0, 2.5] | 0.7% [0.1, 3.7] | 0.0% [0.0, 2.5] | 0.0% [0.0, 2.5] |
| Other generators (8, pooled) | 640 | 0.2% [0.0, 0.9] | 0.0% [0.0, 0.6] | 0.2% [0.0, 0.9] | 0.5% [0.2, 1.4] | 0.5% [0.2, 1.4] | 0.3% [0.1, 1.1] | 0.2% [0.0, 0.9] |
| Real images (7 sources, pooled) | 1,200 | 0.8% [0.4, 1.4] | 0.4% [0.2, 1.0] | 0.3% [0.1, 0.9] | 0.8% [0.5, 1.5] | 0.4% [0.2, 1.0] | 0.6% [0.3, 1.2] | 0.3% [0.1, 0.9] |

Every condition stays within the false-positive budget: at most 0.8% of real images and 0.9% of
other generators' images are flagged in any of the ten conditions (largest: Qwen-Image after
`src95+half`, 3 of 80; RICO app screenshots after `src95+crop`, 6 of 150). The detector
abstained on 1.2% of the scored cases: images smaller than it needs, 16 real ones as stored and
the rest after a crop or a halving. They count as not flagged.

For the README, two rows are grouped after the scoring: Treasure's unversioned folder and So-Fake,
the Nano Banana images still at the size the generator produced them, not resized or re-saved by
others ("original Nano Banana images", n = 468: 405 PNG from Treasure; 35 PNG and 28 JPEG from
So-Fake, all 1024 x 1024). The same scores, pooled: none 97.0% [95.0, 98.2], crop 95.5%
[93.2, 97.0], half 96.4% [94.3, 97.7], screenshot 96.6% [94.5, 97.9], JPEG 75 18.2% [14.9, 21.9],
and saved as JPEG at quality 95 with nothing else (`src95+none`) 71.8% [67.6, 75.7]. On real
images, `src95+none` flags 0.7% [0.3, 1.3]. The grouping changes no threshold and no level.

- **No level is reached.** 64.9% of unmodified Nano Banana images are found, against 95%.
- **What holds:** square and near-square images at Google's own sizes, as generated. Treasure's
  unversioned Nano Banana folder (its sizes, 1024 x 1024 to 1536 x 672, are those of the first
  Nano Banana, Gemini 2.5 Flash Image) is found in 96 to 97% of cases as it is, cropped, halved or
  screenshotted. So-Fake's Nano Banana, all 1024 x 1024, in 92 to 97%. The `google-b` pattern
  therefore also covers the first Nano Banana. False positives hold on sources the detector never
  saw.
- **Wide and very large images:** Treasure's Nano Banana Pro images are 1408 x 768, 2816 x 1536 or
  5632 x 3072: 23%, 63% and 71% of them are found unmodified. Every watermarked image of the
  design set was square, so this is a gap in the design set, not a tuning error. Why wide Pro
  images lose the pattern is not known yet.
- **JPEG 75 does not carry over:** 93% on the design set, 20% here, and 14% on the unversioned
  folder that is found at 97% unmodified. On that folder, 37 of 47 square images survive JPEG 75
  but only 21 of 358 non-square ones: the JPEG statistic was learned on square 1024 px images
  only.
- **Images re-encoded before they were collected are lost:** OpenFake's Nano Banana images are
  JPEGs at sizes Google does not generate (1280 x 704, 1920 x 1080): 0 of 156 found.
- **Imagen and gpt-image:** Treasure's Imagen 4 and Community Forensics' Imagen images show no
  pattern at any size, and Treasure's gpt-image images (most likely gpt-image-1, from before
  OpenAI adopted SynthID) none either. Whether they carry SynthID at all is not known; the portal
  check found some Imagen sets without it.

This held-out set has now been seen. A later version needs a design set with wide and
large Nano Banana Pro images and non-square JPEGs, and another held-out source.

## Held-out test of version 0.1 (2026-12-16): level 1 not reached

The detector at commit `7efa643`, frozen, scored once on Qwen-Image-Bench's Google images
(revision `d2493de`): every image whose ID is divisible by 5, 200 per folder. The protocol was
fixed before any image was scored
([PROTOCOLS.md](PROTOCOLS.md#version-01-fixed-2026-12-16-1835-utc)).
None of these images played a part in building or calibrating the detector. Every image is
1024 x 1024; some are stored as JPEG at high quality (their first quantisation step is 2).

| Images | n | none | crop | jpeg75 | half | screenshot |
|---|---:|---:|---:|---:|---:|---:|
| Nano Banana 2 and Pro, pooled | 400 | 91.0% [87.8, 93.4] | 59.0% [54.1, 63.7] | 67.0% [62.2, 71.4] | 91.5% [88.4, 93.9] | 75.8% [71.3, 79.7] |
| Nano Banana Pro (all PNG) | 200 | 97.0% [93.6, 98.6] | 92.5% [88.0, 95.4] | 70.0% [63.3, 75.9] | 97.0% [93.6, 98.6] | 97.0% [93.6, 98.6] |
| Nano Banana 2, PNG | 58 | 93.1% [83.6, 97.3] | 81.0% [69.1, 89.1] | 62.1% [49.2, 73.4] | 93.1% [83.6, 97.3] | 91.4% [81.4, 96.3] |
| Nano Banana 2, stored as JPEG | 142 | 81.7% [74.5, 87.2] | 2.8% [1.1, 7.0] | 64.8% [56.6, 72.2] | 83.1% [76.1, 88.4] | 39.4% [31.8, 47.7] |
| Imagen 4, PNG | 153 | 95.4% [90.9, 97.8] | 90.8% [85.2, 94.5] | 44.4% [36.8, 52.4] | 95.4% [90.9, 97.8] | 95.4% [90.9, 97.8] |
| Imagen 4, stored as JPEG | 47 | 59.6% [45.3, 72.4] | 0.0% [0.0, 7.6] | 46.8% [33.3, 60.8] | 66.0% [51.7, 77.8] | 2.1% [0.4, 11.1] |
| Imagen 4 Ultra, PNG | 153 | 96.7% [92.6, 98.6] | 93.5% [88.4, 96.4] | 51.0% [43.1, 58.8] | 96.1% [91.7, 98.2] | 96.7% [92.6, 98.6] |
| Imagen 4 Ultra, stored as JPEG | 47 | 48.9% [35.3, 62.8] | 0.0% [0.0, 7.6] | 34.0% [22.2, 48.3] | 48.9% [35.3, 62.8] | 8.5% [3.4, 19.9] |

Every hit was the `google-b` pattern, as expected (two images also matched `google-a`).

- **Level 1 is not reached:** 91.0% of unmodified Nano Banana images are found, against a target
  of 95%. Nano Banana Pro alone reaches 97.0%; Nano Banana 2 does not (85.0%).
- **Level 2 is not reached:** crops (59%) and JPEG 75 (67%) fall below 80%.
- **Why:** every image of the design set was a PNG. A JPEG, even at high quality, weakens the
  pattern; the JPEG statistic still finds most of those images when they are left in place, but
  any crop or rescale on top of it loses them, because that statistic only reads the unshifted,
  unscaled position. JPEG 75 also works less well here than on the design set (44 to 70% against
  93%) even on PNG images, so the JPEG templates do not carry over from one source to another as
  well as the patterns themselves do.
- **What holds:** PNG images from a source the detector never saw, Nano Banana and Imagen 4
  alike, are found in 91 to 97% of cases as they are, cropped, halved or screenshotted.

Qwen-Image-Bench has now been seen; a later version needs another held-out source before it can
claim a level.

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
