"""Pick the thresholds from evaluation scores and write the results table.

Rule (it uses the unwatermarked images only: real photos and images from other generators):
  An image is flagged when, for any pattern, its PCE is above that pattern's threshold, or its
  JPEG z is above the z threshold. Each of these statistics gets the same share q of the false
  positive budget: its threshold is the lowest value (on a 0.5 grid for PCE, 0.05 for z) that at
  most a fraction q of the unwatermarked images exceed, in every condition. q is the largest value
  (on a 0.0005 grid) for which the union still flags at most 1% of the real photos, and at most 1%
  of the other generators' images, in every condition.

  Version 0.1 used the real photos only. In version 0.2 that rule flagged 2% of the other
  generators' images after JPEG 75, so they now count too.

    uv run python scripts/calibrate.py scores.jsonl --write
"""

from __future__ import annotations

import argparse
import json
import math
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np

from synthid_detector.conditions import ALL_CONDITIONS

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "src" / "synthid_detector" / "patterns" / "patterns.json"
RESULTS = ROOT / "docs" / "RESULTS.md"
FPR_BUDGET = 0.01
Thresholds = dict[str, float]
"""PCE threshold per pattern id, plus the z threshold under the key "z"."""


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def load(path: Path) -> list[dict[str, Any]]:
    out = []
    for line in path.read_text().splitlines():
        r = json.loads(line)
        s = r.get("scores") or {}
        r["pces"] = {k: float(v["pce"]) for k, v in s.items()}
        r["z"] = max((v["z"] for v in s.values() if v["z"] is not None), default=-99.0)
        out.append(r)
    return out


def flagged(rows: list[dict[str, Any]], t: Thresholds) -> np.ndarray:
    return np.array(
        [r["z"] > t["z"] or any(v > t[k] for k, v in r["pces"].items()) for r in rows],
        dtype=bool,
    )


def present(rows: list[dict[str, Any]]) -> list[str]:
    seen = {r["condition"] for r in rows}
    return [c for c in ALL_CONDITIONS if c in seen]


def _lowest(values: list[np.ndarray], q: float, grid: np.ndarray) -> float:
    """Lowest grid value that at most a fraction q of each array exceeds."""
    for t in grid:
        if all(float((v > t).mean()) <= q for v in values):
            return float(t)
    return float(grid[-1])


def thresholds_at(negatives: dict[str, list[dict[str, Any]]], q: float) -> Thresholds:
    pats = sorted({k for rs in negatives.values() for r in rs for k in r["pces"]})
    out: Thresholds = {}
    for k in pats:
        vals = [np.array([r["pces"][k] for r in rs]) for rs in negatives.values()]
        out[k] = _lowest(vals, q, np.arange(20.0, 400.01, 0.5))
    zs = [np.array([r["z"] for r in rs]) for rs in negatives.values()]
    out["z"] = _lowest(zs, q, np.arange(2.0, 15.01, 0.05))
    return out


def by_condition(rows: list[dict[str, Any]], kinds: set[str]) -> dict[str, list[dict[str, Any]]]:
    return {
        c: [r for r in rows if r["kind"] in kinds and r["condition"] == c] for c in present(rows)
    }


def choose(rows: list[dict[str, Any]]) -> Thresholds:
    negatives = by_condition(rows, {"real", "other"})
    checks = [by_condition(rows, {k}) for k in ("real", "other")]
    best: Thresholds | None = None
    for q in np.arange(0.0005, FPR_BUDGET + 1e-9, 0.0005):
        t = thresholds_at(negatives, float(q))
        if all(
            flagged(rs, t).mean() <= FPR_BUDGET for check in checks for rs in check.values() if rs
        ):
            best = t
    if best is None:
        raise SystemExit("no thresholds keep every condition within the budget")
    return best


def table(rows: list[dict[str, Any]], t: Thresholds) -> str:
    conds = present(rows)
    groups: dict[str, dict[str, list[dict[str, Any]]]] = defaultdict(lambda: defaultdict(list))
    kinds: dict[str, str] = {}
    for r in rows:
        groups[r["group"]][r["condition"]].append(r)
        kinds[r["group"]] = r["kind"]
    order = sorted(groups, key=lambda g: ({"watermarked": 0, "other": 1, "real": 2}[kinds[g]], g))
    head = "| Images | Kind | n | " + " | ".join(conds) + " |"
    lines = [head, "|---|---|---:|" + "---:|" * len(conds)]

    def cell(rs: list[dict[str, Any]]) -> str:
        k = int(flagged(rs, t).sum())
        lo, hi = wilson(k, len(rs))
        return f"{100 * k / len(rs):.1f}% [{100 * lo:.1f}, {100 * hi:.1f}]"

    for g in order:
        n = len(groups[g]["none"])
        lines.append(
            f"| {g} | {kinds[g]} | {n} | " + " | ".join(cell(groups[g][c]) for c in conds) + " |"
        )
    for kind in ("real", "other"):
        cells = []
        for c in conds:
            rs = [r for r in rows if r["kind"] == kind and r["condition"] == c]
            cells.append(cell(rs))
        n = sum(1 for r in rows if r["kind"] == kind and r["condition"] == "none")
        lines.append(f"| **all {kind}** | {kind} | {n} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def describe(t: Thresholds) -> str:
    pce = ", ".join(f"{k} {v:g}" for k, v in t.items() if k != "z")
    return f"PCE above {pce}; or JPEG z > {t['z']:g}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("scores")
    ap.add_argument("--write", action="store_true", help="update patterns.json and RESULTS.md")
    args = ap.parse_args()
    rows = [r for r in load(Path(args.scores)) if "abstained" not in r]
    t = choose(rows)
    tbl = table(rows, t)
    print(f"{describe(t)}\n\n{tbl}")
    if args.write:
        m = json.loads(MANIFEST.read_text())
        m["thresholds"] = {
            "pce": {k: v for k, v in t.items() if k != "z"},
            "z": round(t["z"], 2),
            "calibrated_on": "design set, docs/RESULTS.md (at most 1% of real photos and 1% of"
            " other generators' images per condition)",
        }
        MANIFEST.write_text(json.dumps(m, indent=2) + "\n")
        text = RESULTS.read_text()
        start, end = "<!-- RESULTS:START -->", "<!-- RESULTS:END -->"
        a, b = text.index(start) + len(start), text.index(end)
        block = f"\nThresholds: {describe(t)}.\n\n{tbl}\n"
        RESULTS.write_text(text[:a] + block + text[b:])


if __name__ == "__main__":
    main()
