"""Draw the README's figures into docs/assets, in a light and a dark version.

The numbers are copied from docs/RESULTS.md (held-out test of version 0.2); change them there
first. The correlation profiles of the "peak" figure and the banner are kept in
docs/assets/peak-profiles.json, so the figures can be redrawn without any image. To recompute
them from a watermarked image and a real photo:

    uv run python scripts/readme_figures.py --from-images NANO_BANANA.png REAL.png
    uv run python scripts/readme_figures.py
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

ASSETS = Path(__file__).resolve().parent.parent / "docs" / "assets"
PROFILES = ASSETS / "peak-profiles.json"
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

# docs/RESULTS.md, "Held-out test of version 0.2": unmodified images, 95% Wilson intervals.
# "Original Nano Banana images" pools Treasure's unversioned Nano Banana folder (405) and
# So-Fake's Nano Banana (63), grouped after the scoring.
HELD_OUT: list[tuple[str, str, int, float, float, float, str]] = [
    ("Original Nano Banana images", "Treasure and So-Fake, own sizes", 468, 97.0, 95.0, 98.2, "wm"),
    (
        "Nano Banana Pro, wide and large",
        "Treasure's copies, 1408 to 5632 px wide",
        376,
        50.8,
        45.8,
        55.8,
        "wm",
    ),
    ("Nano Banana re-saved as JPEG by others", "OpenFake, resized", 181, 11.0, 7.3, 16.5, "wm"),
    ("All of the above, pooled", "3 sources", 1025, 64.9, 61.9, 67.7, "pool"),
    ("Real photos", "7 sources", 1200, 0.8, 0.4, 1.4, "neg"),
    ("Images from other generators", "8 models without SynthID", 640, 0.2, 0.0, 0.9, "neg"),
]
TILES: list[tuple[str, str, str, str]] = [
    ("97%", "of original Nano Banana images found", "468 images it never saw", "wm"),
    ("96%", "still found after a crop, a resize", "or a screenshot (95.5 to 96.6%)", "wm"),
    ("0.8%", "of real photos wrongly flagged", "1,200 photos, at most 0.8% per edit", "neg"),
]

EDITS = ["As generated", "Cropped", "Half size", "Screenshot", "JPEG 95", "JPEG 75"]
EDIT_SERIES: list[tuple[str, str, list[tuple[float, float, float]]]] = [
    (
        "Original Nano Banana images, found (n = 468)",
        "wm",
        [(97.0, 95.0, 98.2), (95.5, 93.2, 97.0), (96.4, 94.3, 97.7), (96.6, 94.5, 97.9)]
        + [(71.8, 67.6, 75.7), (18.2, 14.9, 21.9)],
    ),
    (
        "Real photos, wrongly flagged (n = 1,200)",
        "neg",
        [(0.8, 0.4, 1.4), (0.4, 0.2, 1.0), (0.8, 0.5, 1.5), (0.4, 0.2, 1.0)]
        + [(0.7, 0.3, 1.3), (0.3, 0.1, 0.9)],
    ),
]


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


def _bar_h(x0: float, y: float, w: float, h: float, fill: str) -> str:
    """Horizontal bar: square at the baseline, 4 px rounded at the data end."""
    w = max(w, 2.0)
    r = min(4.0, w / 2, h / 2)
    return (
        f'<path d="M{x0:.1f},{y:.1f} h{w - r:.1f} a{r},{r} 0 0 1 {r},{r} v{h - 2 * r:.1f} '
        f'a{r},{r} 0 0 1 {-r},{r} h{-(w - r):.1f} z" fill="{fill}"/>'
    )


def _bar_v(x: float, y0: float, w: float, h: float, fill: str) -> str:
    """Column: square at the baseline ``y0``, 4 px rounded at the top."""
    h = max(h, 2.0)
    r = min(4.0, w / 2, h / 2)
    return (
        f'<path d="M{x:.1f},{y0:.1f} v{-(h - r):.1f} a{r},{r} 0 0 1 {r},{-r} h{w - 2 * r:.1f} '
        f'a{r},{r} 0 0 1 {r},{r} v{h - r:.1f} z" fill="{fill}"/>'
    )


def held_out(t: dict[str, str]) -> str:
    w, left, plot_w = 860, 300, 470
    body = [
        _text(0, 22, "Held-out test of version 0.2", t["text"], 18, font_weight="600"),
        _text(
            0,
            44,
            "3,403 images from public datasets the detector never saw, scored once.",
            t["muted"],
            13,
        ),
    ]
    tile_w = w / len(TILES)
    for i, (big, line1, line2, kind) in enumerate(TILES):
        tx = i * tile_w
        body.append(f'<rect x="{tx:.1f}" y="66" width="4" height="84" rx="2" fill="{t[kind]}"/>')
        body.append(_text(tx + 16, 108, big, t["text"], 40, font_weight="700"))
        body.append(_text(tx + 16, 128, line1, t["text"], 13))
        body.append(_text(tx + 16, 146, line2, t["muted"], 12))
    top, row = 186, 44
    body.append(
        _text(
            0,
            top - 12,
            "Share flagged as carrying SynthID, images as stored. Whiskers: 95% interval.",
            t["muted"],
            13,
        )
    )
    groups = [("Nano Banana, should be found", 0, 4), ("No SynthID, should not be flagged", 4, 6)]
    y = float(top)
    ys: list[float] = []
    for title, a, b in groups:
        body.append(_text(0, y + 12, title.upper(), t["muted"], 11, letter_spacing="0.6"))
        y += 22
        for _ in range(a, b):
            ys.append(y)
            y += row
        y += 10
    bottom = y - 10
    x = lambda v: left + plot_w * v / 100  # noqa: E731
    for v in (0, 25, 50, 75, 100):
        body.append(
            f'<line x1="{x(v):.1f}" y1="{top + 20}" x2="{x(v):.1f}" y2="{bottom}" '
            f'stroke="{t["grid"]}" stroke-width="1"/>'
        )
        body.append(_text(x(v), bottom + 18, f"{v}%", t["muted"], 11, text_anchor="middle"))
    for (name, src, n, v, lo, hi, kind), yy in zip(HELD_OUT, ys, strict=True):
        weight = "700" if yy == ys[0] else "400"
        body.append(_text(0, yy + 14, name, t["text"], 13, font_weight=weight))
        body.append(_text(0, yy + 31, f"{src} &#183; n = {n:,}", t["muted"], 11))
        bh, by = 18, yy + 6
        body.append(_bar_h(left, by, x(v) - left, bh, t[kind]))
        cy = by + bh / 2
        body.append(
            f'<path d="M{x(lo):.1f},{cy - 5} v10 M{x(lo):.1f},{cy} H{x(hi):.1f} '
            f'M{x(hi):.1f},{cy - 5} v10" stroke="{t["text"]}" stroke-width="1.5" fill="none"/>'
        )
        body.append(
            _text(max(x(v), x(hi)) + 8, cy + 4.5, f"{v:.1f}%", t["text"], 13, font_weight="600")
        )
    return _svg(w, int(bottom + 30), body, "Held-out detection rates of version 0.2")


def edits(t: dict[str, str]) -> str:
    w, h = 860, 380
    left, plot_top, plot_h, plot_w = 44, 112, 210, 800
    base = plot_top + plot_h
    body = [
        _text(
            0,
            22,
            "Original Nano Banana images after common edits",
            t["text"],
            18,
            font_weight="600",
        ),
        _text(
            0,
            44,
            "Held-out, share flagged after each edit. JPEG 95 is the format Gemini serves its "
            "images in.",
            t["muted"],
            13,
        ),
    ]
    lx = 0.0
    for name, kind, _ in EDIT_SERIES:
        body.append(f'<rect x="{lx}" y="62" width="12" height="12" rx="2" fill="{t[kind]}"/>')
        body.append(_text(lx + 18, 72.5, name, t["text"], 12))
        lx += 18 + 7.2 * len(name) + 26
    y = lambda v: base - plot_h * v / 100  # noqa: E731
    for v in (0, 25, 50, 75, 100):
        body.append(
            f'<line x1="{left}" y1="{y(v):.1f}" x2="{left + plot_w}" y2="{y(v):.1f}" '
            f'stroke="{t["grid"]}" stroke-width="1"/>'
        )
        body.append(_text(left - 8, y(v) + 4, f"{v}%", t["muted"], 11, text_anchor="end"))
    slot = plot_w / len(EDITS)
    bw, gap = 24, 2
    group_w = len(EDIT_SERIES) * bw + (len(EDIT_SERIES) - 1) * gap
    for i, edit in enumerate(EDITS):
        gx = left + slot * i + (slot - group_w) / 2
        for j, (_, kind, vals) in enumerate(EDIT_SERIES):
            v, lo, hi = vals[i]
            bx = gx + j * (bw + gap)
            body.append(_bar_v(bx, base, bw, base - y(v), t[kind]))
            cx = bx + bw / 2
            if kind != "neg":
                body.append(
                    f'<path d="M{cx - 4},{y(hi):.1f} h8 M{cx},{y(hi):.1f} V{y(lo):.1f} '
                    f'M{cx - 4},{y(lo):.1f} h8" stroke="{t["text"]}" stroke-width="1.5" '
                    f'fill="none"/>'
                )
            label = f"{v:.0f}" if v >= 10 else f"{v:.1f}"
            body.append(_text(cx, min(y(v), y(hi)) - 6, label, t["text"], 11, text_anchor="middle"))
        body.append(
            _text(left + slot * (i + 0.5), base + 20, edit, t["text"], 13, text_anchor="middle")
        )
    body.append(
        _text(
            0,
            h - 10,
            "Whiskers: 95% interval. Images from other generators stay at or under 1% too.",
            t["muted"],
            12,
        )
    )
    return _svg(w, h, body, "Detection rates of version 0.2 after common edits")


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
    args = ap.parse_args()
    ASSETS.mkdir(parents=True, exist_ok=True)
    if args.from_images:
        prof = profiles_from_images(Path(args.from_images[0]), Path(args.from_images[1]))
        PROFILES.write_text(json.dumps(prof) + "\n")
    prof = json.loads(PROFILES.read_text())
    for mode, t in THEMES.items():
        figures = {
            "banner": banner(t, prof),
            "held-out": held_out(t),
            "edits": edits(t),
            "peak": peak(t, prof),
        }
        for name, svg in figures.items():
            (ASSETS / f"{name}-{mode}.svg").write_text(svg)
    print(f"wrote {len(THEMES) * 4} figures to {ASSETS}")


if __name__ == "__main__":
    main()
