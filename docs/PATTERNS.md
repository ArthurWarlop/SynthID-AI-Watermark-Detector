# Patterns

Every pattern the detector knows: where it was learned from, how, and under which licence. The
exact list of images behind each file is in [`pattern-sources/`](pattern-sources/).

A pattern file is the **average residual** of many images that carry the same watermark: each
image is stretched to 1024 x 1024, reduced to its fine noise (the image minus a Gaussian blur,
sigma 1), and averaged. Content differs from image to image and cancels out; the watermark's fixed
part stays. The part that repeats every 8 pixels is removed, because generators and JPEG leave
such grids too.

| Pattern | Company | Models | Domain | Learned from | Images |
|---|---|---|---|---|---:|
| `google-b` | Google | Nano Banana 2 (Gemini 3.1 Flash Image), Nano Banana Pro (Gemini 3 Pro Image); also Imagen 4 where watermarked | chroma, half resolution | T2I-CoReBench, Nano Banana 2 and Pro, 1024 px PNG | 3,312 |
| `google-a` | Google | Gemini 2.0 Flash image output; also Imagen 3 where watermarked | chroma, half resolution | T2I-CoReBench, Gemini 2.0 Flash, stretched to 1024 px | 2,144 |
| `openai-a` | OpenAI | gpt-image-2, gpt-image-2.5 | RGB, half resolution | synthid-research-2026, gpt-image-2, 1254 px PNG | 200 |

The two Google patterns also carry a **JPEG template** (the same average after a JPEG round trip
at quality 60 to 95) for the zero-shift JPEG statistic, and share a JPEG noise model learned from
400 images of FLUX.2 and Qwen-Image-2.1 (synthid-research-2026), which carry no SynthID.

`google-b` has a second file, `google-b-wide.npz`: the same three averages over 537 Nano Banana Pro
images of 1408 x 768, taken at that size without stretching. Comparing the two shows that the
pattern has two parts. One stretches with the image, as version 0.3 assumed. The other sits at
fixed pixels counted from the top-left corner, whatever the image's size: between the two JPEG
averages in RGB, the unstretched match is the stronger one (PCE 2,772 against 715), and it is
equally strong in every region of the image. Not every Nano Banana image has the second part: the
set of the version 0.4 held-out test shows none of it, so it may come from the models rather than
from the watermark. On an image that is not square, the detector uses
both files (see [RESULTS.md](RESULTS.md#version-04-2027-01-01-jpeg-on-wide-images)).

## How the patterns were told apart

- Templates of different patterns are unrelated: `google-a` and `google-b` correlate at 0.004.
  Each template fires on its own family only: the `openai-a` template finds 0 of 100 Nano Banana
  images, and a Nano Banana template finds 2 of 100 gpt-image-2 images, the same as on images
  without SynthID.
- Each Google pattern is shared by models of different architectures (`google-b`: Nano Banana
  and Imagen 4; `google-a`: Gemini 2.0 Flash and Imagen 3), which a generator's fingerprint
  would not be.
- The same model carries the pattern in one dataset and not in another (Imagen 4: yes in
  T2I-CoReBench, no in Treasure and So-Fake). Google's SynthID Detector agrees on the images
  checked so far: see [RESULTS.md](RESULTS.md#check-against-googles-detector).

## Sources and licences

| Dataset | Revision | Licence | Used for |
|---|---|---|---|
| [lioooox/T2I-CoReBench-Images](https://huggingface.co/datasets/lioooox/T2I-CoReBench-Images) | `2350e0f` | Apache-2.0 (dataset card); the images are outputs of proprietary APIs, whose terms may also apply | `google-b`, `google-a` |
| [kaupane/nano-banana-pro-gen](https://huggingface.co/datasets/kaupane/nano-banana-pro-gen) | `5c61390` | None stated on the card; no image of it is redistributed | `google-b-wide` |
| [bigdatamark/synthid-research](https://huggingface.co/datasets/bigdatamark/synthid-research) | `af707a1` | CC-BY-4.0 (dataset card; its terms page claims no copyright in the images) | `openai-a`, JPEG noise model |

The pattern files hold averages over thousands of images and no image content. The image lists
are kept so anyone can rebuild them.

## Adding a pattern

When a company starts watermarking with a new pattern, or a new model carries one, about 200
images of that model are enough:

```bash
synthid-detector build path/to/images --id google-c --company Google \
    --models "Nano Banana 3" --domain chroma_half --out google-c.npz
```

Then add the printed entry to `patterns.json`, recalibrate the thresholds on real photos
(`scripts/evaluate.py`, `scripts/calibrate.py`), and record the source in this file. Learn only
from public images; generating images to study a watermark is outside this project's rules.
