# Held-out test protocols

Each held-out test is fixed in writing before any of its images is scored: the frozen commit, the
images, the conditions and what counts as reaching a level. The detector then runs once, with no
change afterwards. The results are in [RESULTS.md](RESULTS.md).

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
