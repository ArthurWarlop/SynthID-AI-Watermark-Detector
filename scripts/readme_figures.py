"""Draw the README's figures into docs/assets, in a light and a dark version.

The results are copied from docs/RESULTS.md (held-out test of version 0.2); change them there
first. The figures that come from images keep their data in docs/assets, so every figure can be
redrawn without any image: the correlation profiles of the "peak" figure and the banner in
peak-profiles.json, and the pattern crops in pattern-crops.json. To recompute them:

    uv run python scripts/readme_figures.py --from-images NANO_BANANA.png REAL.png
    uv run python scripts/readme_figures.py --average WATERMARKED.txt REAL.txt
    uv run python scripts/readme_figures.py

WATERMARKED.txt and REAL.txt list one image path per line: at least 100 Nano Banana images, and
the real photos to average.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

ASSETS = Path(__file__).resolve().parent.parent / "docs" / "assets"
PROFILES = ASSETS / "peak-profiles.json"
CROPS = ASSETS / "pattern-crops.json"
MANIFEST = ASSETS.parent.parent / "src" / "synthid_detector" / "patterns" / "patterns.json"
THRESHOLD = json.loads(MANIFEST.read_text())["thresholds"]["pce"]["google-b"]
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"

THEMES: dict[str, dict[str, str]] = {
    "light": {
        "text": "#191919",
        "muted": "#666666",
        "grid": "#e1e4e8",
        "wm": "#257de0",
        "pool": "#00b894",
        "neg": "#f47230",
    },
    "dark": {
        "text": "#efefef",
        "muted": "#9c9c9c",
        "grid": "#30363d",
        "wm": "#338ced",
        "pool": "#00a888",
        "neg": "#e76624",
    },
}


def _svg(w: int, h: int, body: list[str], label: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{label}" font-family="{FONT}">\n'
        + "\n".join(body)
        + "\n</svg>\n"
    )


def _text(x: float, y: float, s: str, fill: str, size: int = 13, **kw: Any) -> str:
    extra = "".join(f' {k.replace("_", "-")}="{v}"' for k, v in kw.items())
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}"{extra}>{s}</text>'


# docs/RESULTS.md, "Held-out test of version 0.2": share found (%), 95% Wilson interval.
# "Original Nano Banana images" pools Treasure's unversioned Nano Banana folder (405) and
# So-Fake's Nano Banana (63), grouped after the scoring. JPEG 95 is `src95+none`.
EDITS = ["As generated", "Cropped", "Half size", "Screenshot", "JPEG 95", "JPEG 75"]
RESULTS: list[tuple[str, str, list[tuple[float, float, float]]]] = [
    (
        "Original Nano Banana images",
        "Treasure and So-Fake, n = 468",
        [(97.0, 95.0, 98.2), (95.5, 93.2, 97.0), (96.4, 94.3, 97.7), (96.6, 94.5, 97.9)]
        + [(71.8, 67.6, 75.7), (18.2, 14.9, 21.9)],
    ),
    (
        "Wide and large Nano Banana Pro",
        "Treasure, n = 376",
        [(50.8, 45.8, 55.8), (14.9, 11.7, 18.8), (48.9, 43.9, 54.0), (33.8, 29.2, 38.7)]
        + [(48.1, 43.1, 53.2), (27.4, 23.1, 32.1)],
    ),
    (
        "Nano Banana re-saved by others",
        "OpenFake, n = 181",
        [(11.0, 7.3, 16.5), (10.5, 6.8, 15.8), (10.5, 6.8, 15.8), (9.9, 6.4, 15.2)]
        + [(9.4, 5.9, 14.5), (7.7, 4.7, 12.6)],
    ),
]
# Sequential blue, 0% to 100%: the light theme fades to the page, the dark theme to its surface.
RAMPS = {"light": ("#eef4fc", "#1f5fae"), "dark": ("#1c2633", "#2b6fc4")}


def _mix(a: str, b: str, f: float) -> str:
    ca = [int(a[i : i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i : i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * f):02x}" for x, y in zip(ca, cb, strict=True))


def _luminance(c: str) -> float:
    r, g, b = (int(c[i : i + 2], 16) / 255 for i in (1, 3, 5))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def results(t: dict[str, str], mode: str) -> str:
    w, left, top = 860, 270, 96
    cw, ch, gap = (w - left) / len(EDITS), 58, 2
    lo, hi = RAMPS[mode]
    body = [
        _text(0, 22, "How many Nano Banana images are found", t["text"], 18, font_weight="600"),
        _text(
            0,
            44,
            "Held-out test of version 0.2: public images the detector never saw, scored once.",
            t["muted"],
            13,
        ),
        _text(
            0, 62, "Each cell: share found after that edit, with its 95% interval.", t["muted"], 13
        ),
    ]
    for j, name in enumerate(EDITS):
        cx = left + cw * j + cw / 2
        body.append(_text(cx, top - 10, name, t["text"], 13, text_anchor="middle"))
    for i, (name, sub, cells) in enumerate(RESULTS):
        y = top + i * (ch + gap)
        weight = "600" if i == 0 else "400"
        body.append(_text(0, y + ch / 2 - 2, name, t["text"], 14, font_weight=weight))
        body.append(_text(0, y + ch / 2 + 16, sub, t["muted"], 12))
        for j, (v, a, b) in enumerate(cells):
            x = left + cw * j
            fill = _mix(lo, hi, v / 100)
            ink = "#ffffff" if _luminance(fill) < 0.55 else "#191919"
            sub_ink = "#dce9f8" if ink == "#ffffff" else "#4d4d4d"
            body.append(
                f'<rect x="{x + gap / 2:.1f}" y="{y:.1f}" width="{cw - gap:.1f}" height="{ch}" '
                f'rx="4" fill="{fill}"><title>{name}, {EDITS[j]}: {v:g}% [{a:g}, {b:g}]</title>'
                "</rect>"
            )
            body.append(
                _text(
                    x + cw / 2,
                    y + 28,
                    f"{v:.0f}%",
                    ink,
                    18,
                    text_anchor="middle",
                    font_weight="600",
                )
            )
            body.append(
                _text(x + cw / 2, y + 46, f"{a:.0f} to {b:.0f}", sub_ink, 11, text_anchor="middle")
            )
    h = top + len(RESULTS) * (ch + gap) + 8
    return _svg(w, int(h), body, "Share of Nano Banana images found by version 0.2 after each edit")


def _png_data(rgb: np.ndarray, scale: int) -> str:
    import base64
    import io

    from PIL import Image

    big = np.repeat(np.repeat(rgb, scale, 0), scale, 1)
    buf = io.BytesIO()
    Image.fromarray(big.astype(np.uint8)).save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def _diverging(v: np.ndarray, t: dict[str, str]) -> np.ndarray:
    """Values in standard deviations to RGB: blue below zero, orange above, near-white at zero."""
    hexes = (t["wm"], "#f2f2f2", t["neg"])
    lo, mid, hi = (np.array([int(c[i : i + 2], 16) for i in (1, 3, 5)], float) for c in hexes)
    f = np.clip(v / 2.0, -1.0, 1.0)[..., None]
    return np.where(f < 0, mid + (lo - mid) * -f, mid + (hi - mid) * f)


def pattern(t: dict[str, str], crops: dict[str, Any]) -> str:
    w, size, top = 860, 152, 84
    gap = (w - 5 * size) / 4
    body = [
        _text(
            0,
            22,
            "The watermark appears as more images are averaged",
            t["text"],
            18,
            font_weight="600",
        ),
        _text(
            0,
            44,
            "The same 32 x 32 pixel corner of the fine colour noise (Cr), each pixel scaled to its",
            t["muted"],
            13,
        ),
        _text(
            0,
            62,
            "spread: blue below zero, orange above. r: correlation with the pattern.",
            t["muted"],
            13,
        ),
    ]
    for i, p in enumerate(crops["panels"]):
        x = i * (size + gap)
        rgb = _diverging(np.asarray(p["values"], float), t)
        body.append(
            f'<image x="{x:.1f}" y="{top}" width="{size}" height="{size}" '
            f'href="{_png_data(rgb, 8)}"/>'
        )
        weight = "600" if p["key"] == "pattern" else "400"
        body.append(_text(x, top + size + 22, p["label"], t["text"], 13, font_weight=weight))
        body.append(_text(x, top + size + 40, p["note"], t["muted"], 12))
    return _svg(w, top + size + 52, body, "The google-b pattern emerging from averaged image noise")


def crops_from_images(watermarked: list[Path], real: list[Path]) -> dict[str, Any]:
    """The same corner of the averaged Cr residual of 1, 10 and 100 images, the pattern, and real
    photos; values in standard deviations of each average, and each average's correlation with
    the whole pattern."""
    from synthid_detector.build import remove_periodic
    from synthid_detector.image import chroma_half, load_rgb, normalise
    from synthid_detector.patterns import load_patterns

    p = next(x for x in load_patterns().patterns if x.id == "google-b")
    if p.template is None:
        raise ValueError("google-b has no image-space template")
    pat = np.asarray(p.template, np.float32)

    def average(paths: list[Path]) -> np.ndarray:
        acc = sum(chroma_half(normalise(load_rgb(q))) for q in paths)
        return remove_periodic(np.asarray(acc, np.float32) / len(paths))

    def corr(a: np.ndarray) -> float:
        a, b = a - a.mean(), pat - pat.mean()
        return float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum()))

    def panel(key: str, label: str, note: str, x: np.ndarray) -> dict[str, Any]:
        c = x[1, CORNER, CORNER]
        v = (c - c.mean()) / c.std()
        return {"key": key, "label": label, "note": note, "values": np.round(v, 2).tolist()}

    out = []
    for n in (1, 10, 100):
        a = average(watermarked[:n])
        label = "1 Nano Banana image" if n == 1 else f"{n} images"
        out.append(panel(f"wm{n}", label, f"r = {corr(a) + 0.0:.2f}", a))
    out.append(panel("pattern", "The google-b pattern", "averaged over 3,312 images", pat))
    a = average(real)
    r = corr(a)
    out.append(
        panel("real", f"{len(real)} real photos", f"r = {0.0 if abs(r) < 0.005 else r:.2f}", a)
    )
    return {"panels": out}


CORNER = slice(240, 272)


def _polyline(vals: list[float], x0: float, w: float, y0: float, h: float, vmax: float) -> str:
    n = len(vals)
    pts = " ".join(
        f"{x0 + w * i / (n - 1):.1f},{y0 + h - h * min(v, vmax) / vmax:.1f}"
        for i, v in enumerate(vals)
    )
    return pts


def peak(t: dict[str, str], prof: dict[str, Any]) -> str:
    w, left, plot_w, ph = 860, 44, 800, 120
    vmax = 100.0
    body = [
        _text(0, 22, "What the detector sees", t["text"], 18, font_weight="600"),
        _text(
            0,
            44,
            "Correlation of an image's fine noise with the google-b pattern, at every shift. "
            "Height in standard deviations.",
            t["muted"],
            13,
        ),
    ]
    panels = [
        ("wm", "A Nano Banana 2 image", prof["watermarked"], "wm"),
        ("real", "A real photo", prof["real"], "neg"),
    ]
    y0 = 70
    for key, title, data, kind in panels:
        vals = [float(v) for v in data["profile"]]
        body.append(_text(0, y0 + 14, title, t["text"], 13, font_weight="600"))
        top = y0 + 24
        for v in (0, 50, 100):
            yy = top + ph - ph * v / vmax
            body.append(
                f'<line x1="{left}" y1="{yy:.1f}" x2="{left + plot_w}" y2="{yy:.1f}" '
                f'stroke="{t["grid"]}" stroke-width="1"/>'
            )
            body.append(_text(left - 8, yy + 4, f"{v}", t["muted"], 11, text_anchor="end"))
        pts = _polyline(vals, left, plot_w, top, ph, vmax)
        body.append(
            f'<polyline points="{pts}" fill="none" stroke="{t[kind]}" stroke-width="2" '
            f'stroke-linejoin="round"/>'
        )
        pce = float(data["pce"])
        if key == "wm":
            i = int(np.argmax(vals))
            px = left + plot_w * i / (len(vals) - 1)
            py = top + ph - ph * min(vals[i], vmax) / vmax
            body.append(_text(px + 14, py + 14, "One sharp peak at zero shift", t["text"], 13))
            body.append(
                _text(
                    px + 14,
                    py + 32,
                    f"PCE {pce:,.0f}, threshold {THRESHOLD:g}: found",
                    t["muted"],
                    13,
                )
            )
        else:
            mid = left + plot_w / 2 + 14
            body.append(_text(mid, top + ph - 82, "No peak anywhere", t["text"], 13))
            body.append(
                _text(
                    mid,
                    top + ph - 64,
                    f"PCE {pce:,.0f}, threshold {THRESHOLD:g}: not found",
                    t["muted"],
                    13,
                )
            )
        y0 = top + ph + 26
    body.append(
        _text(
            left + plot_w / 2,
            y0 + 6,
            "Shift between the image and the pattern (the watermark sits at zero shift)",
            t["muted"],
            11,
            text_anchor="middle",
        )
    )
    return _svg(w, int(y0 + 18), body, "Correlation peak of a watermarked image and a real photo")


def banner(t: dict[str, str], prof: dict[str, Any]) -> str:
    w, h = 860, 178
    vals = [float(v) for v in prof["watermarked"]["profile"]]
    pts = _polyline(vals, 470, 380, 30, 120, 100.0)
    body = [
        _text(0, 70, "SynthID Detector", t["text"], 40, font_weight="700"),
        _text(0, 104, "Finds the invisible watermark in AI images", t["muted"], 18),
        _text(0, 130, "from Google and OpenAI. Offline, on a laptop CPU.", t["muted"], 18),
        f'<line x1="470" y1="150" x2="850" y2="150" stroke="{t["grid"]}" stroke-width="1"/>',
        f'<polyline points="{pts}" fill="none" stroke="{t["wm"]}" stroke-width="2" '
        f'stroke-linejoin="round"/>',
        _text(
            850, 170, "A Nano Banana image against its pattern", t["muted"], 11, text_anchor="end"
        ),
    ]
    return _svg(w, h, body, "SynthID Detector")


def profiles_from_images(watermarked: Path, real: Path) -> dict[str, Any]:
    """Column-wise maximum of the google-b correlation map, in standard deviations, 256 bins."""
    import scipy.fft as sfft

    from synthid_detector.correlate import pce, whitened_spectrum
    from synthid_detector.image import chroma_half, load_rgb, normalise
    from synthid_detector.patterns import load_patterns

    p = next(x for x in load_patterns().patterns if x.id == "google-b")
    out: dict[str, Any] = {}
    for key, path in (("watermarked", watermarked), ("real", real)):
        x = chroma_half(normalise(load_rgb(path)))
        c = np.asarray(
            sfft.irfft2(whitened_spectrum(x) * p.conj_template, s=x.shape[-2:], axes=(-2, -1)),
            dtype=np.float32,
        ).sum(axis=0)
        m = np.fft.fftshift(c / c.std()).max(axis=0)
        binned = m.reshape(-1, 2).max(axis=1)
        out[key] = {"pce": round(pce(c), 1), "profile": [round(float(v), 2) for v in binned]}
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--from-images", nargs=2, metavar=("WATERMARKED", "REAL"))
    ap.add_argument("--average", nargs=2, metavar=("WATERMARKED_LIST", "REAL_LIST"))
    args = ap.parse_args()
    ASSETS.mkdir(parents=True, exist_ok=True)
    if args.from_images:
        prof = profiles_from_images(Path(args.from_images[0]), Path(args.from_images[1]))
        PROFILES.write_text(json.dumps(prof) + "\n")
    if args.average:
        lists = [[Path(x) for x in Path(f).read_text().split("\n") if x] for f in args.average]
        CROPS.write_text(json.dumps(crops_from_images(lists[0], lists[1])) + "\n")
    prof = json.loads(PROFILES.read_text())
    crops = json.loads(CROPS.read_text())
    n = 0
    for mode, t in THEMES.items():
        figures = {
            "banner": banner(t, prof),
            "results": results(t, mode),
            "pattern": pattern(t, crops),
            "peak": peak(t, prof),
        }
        for name, svg in figures.items():
            (ASSETS / f"{name}-{mode}.svg").write_text(svg)
            n += 1
    print(f"wrote {n} figures to {ASSETS}")


if __name__ == "__main__":
    main()
