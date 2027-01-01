# Held-out test protocols

Each held-out test is fixed in writing before any of its images is scored: the frozen commit, the
images, the conditions and what counts as reaching a level. The detector then runs once, with no
change afterwards. The results are in [RESULTS.md](RESULTS.md).

## Version 0.4 (fixed 2027-01-01, 12:54 UTC)

- **Detector:** version 0.4.0, as committed together with this protocol. Patterns and thresholds
  are frozen: PCE above 45.5 (`google-a`), 46.5 (`google-b`) or 74.5 (`openai-a`), or JPEG z above
  4.05. They were set on the design set only.
- **Watermarked images:** [SaunakSS/nano-banana-synthetic-images-1500](https://huggingface.co/datasets/SaunakSS/nano-banana-synthetic-images-1500)
  (revision `ad3a848`, CC BY 4.0), a set I had not used before. Its card says every image comes from
  Nano Banana and carries SynthID; it does not say which version. Of its 1,500 files, 1,044 are
  unique. They fall in four groups by size and format, known from the file headers only, and each
  group gives its first 150 images in the order of their SHA-256, or all it has: square JPEG
  (1024 x 1024; 150 of 537), wide JPEG (1376 x 768; 150 of 279), wide PNG (1408 x 768 and
  1376 x 768 or upright; 132 of 132) and other sizes (96 of 96, most of them 1024 x 559 JPEG).
- **Images without a watermark,** centre-cropped to 1376 x 768 or 1408 x 768, the sizes whose
  search version 0.4 changes: 300 real photos (RAISE-1k 119, Commons phone photos 100, HDR+ 80,
  AIGI-26 1) and 112 images from Seedream (59), Qwen-Image (38) and Midjourney (15), from the
  Treasure dataset. The photos and images themselves were part of the held-out test of version
  0.2, and never of the design set. Square images are searched as in version 0.3.
- **Item list** SHA-256 `03351953...`.
- **Conditions:** the same ten as for version 0.2, with the same seeded operations.
- **Reported:** the share flagged per group and condition with Wilson 95% intervals. The
  watermarked images are also scored with version 0.3, to measure what the change brings. Levels 1
  and 2 are those of version 0.2, judged on the 528 watermarked images pooled as sampled and on the
  conditions applied to the images as stored. Level 3 cannot be reached: the set has no Imagen or
  Gemini 2.0 Flash images known as such.

## Version 0.2 (fixed 2026-12-17, 13:21 UTC)

- **Detector:** commit `ff31ec9` (version 0.2.0). Patterns and thresholds are frozen: PCE above
  47.5 (`google-a`), 47 (`google-b`) or 74.5 (`openai-a`), or JPEG z above 4.1. They were set on
  the design set only.
- **Images:** 3,403 images from public datasets, copied byte for byte from the raw files. Within
  each group the images are taken in the order of `sha256("heldout:dataset:container:member:row")`,
  a key fixed before scoring. Item list SHA-256 `7c9d66d9…`, image checksums SHA-256 `8ee837ce…`.
  None of these images played a part in building or calibrating the detector.
  - **Watermarked:** Nano Banana from Treasure (781: 405 in its "Nano Banana" folder, 376 in
    "Nano-Banana-Pro"), OpenFake (181) and So-Fake (63); Imagen from Treasure (246, Imagen 4),
    So-Fake (81) and Community Forensics (61); gpt-image from Treasure (150).
  - **Other generators, 80 each:** FLUX, Midjourney, Qwen-Image, Seedream and Hunyuan-Image
    (Treasure), Recraft (OpenFake), Ideogram (Community Forensics), Stable Diffusion (Synthbuster).
  - **Real:** AIGI-26 (250), NTIRE (250), RRDataset (250), RAISE-1k (120), RICO app screenshots
    (150), Commons phone photos (100), HDR+ (80).
- **Conditions:** the five edits (none, crop, JPEG 75, half, screenshot) on each image as stored,
  and the same five after a JPEG q95 4:2:0 save (`src95+`), with the same seeded operations as the
  design set. An image the detector abstains on (too small) counts as not flagged, and the number
  of abstentions is reported.
- **Reported:** the share flagged per group and condition, with Wilson 95% intervals, and pooled
  per kind. Levels are judged on the conditions applied to the images as stored; the `src95+`
  conditions are reported alongside.
  - **Level 1:** at least 95% of the pooled Nano Banana images (1,025) detected unmodified, with
    real photos and other generators at or under 1% in every condition.
  - **Level 2:** level 1, and at least 80% of the pooled Nano Banana images after each of crop,
    JPEG 75, half and screenshot.
  - **Level 3:** level 2, and the same rates on Imagen 3 and 4 and Gemini 2.0 Flash. The set holds
    no Gemini 2.0 Flash images, so level 3 cannot be claimed in full here; the Imagen groups are
    reported as measured.
  - The Treasure "Nano Banana" folder does not say which version it holds. If it is the first
    Nano Banana (Gemini 2.5 Flash Image), the detector may not know its pattern. Each source and
    folder is reported on its own as well as pooled, and the pooled rate decides the level.

## Version 0.1 (fixed 2026-12-16, 18:35 UTC)

- **Detector:** commit `7efa643`. Patterns and thresholds (PCE 72, z 4.35) are frozen.
- **Images:** Qwen-Image-Bench (revision `d2493de`), its four Google folders: Nano Banana 2.0,
  Nano Banana Pro, Imagen 4.0 and Imagen 4.0 Ultra. Every image whose bench ID is divisible by 5,
  so 200 per folder and 800 in all. These images played no part in building or calibrating the
  detector.
- **Conditions:** none, crop, JPEG 75, half and screenshot, the same seeded operations as the
  design set.
- **Reported:** the share detected per folder and condition, with Wilson 95% intervals, including
  any JPEG files in the source.
  - **Level 1:** at least 95% of Nano Banana detected unmodified.
  - **Level 2:** at least 80% under each condition.
  - Imagen 4 is reported as measured: some Imagen 4 sets carry no pattern (the portal check
    agrees).
- **Not covered:** false positives on held-out real photos.
