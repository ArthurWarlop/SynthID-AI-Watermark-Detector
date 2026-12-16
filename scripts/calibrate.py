"""Pick the two thresholds from evaluation scores and write the results table.

Rule (fixed before looking at the scores):
  An image is flagged when any pattern has PCE > t_pce or JPEG z > t_z.
  Among all (t_pce, t_z) on a grid, keep those where, under every condition, at most 1% of
  the real photos are flagged. Of those, take the pair with the highest mean detection rate over
  the watermarked groups and conditions.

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

from synthid_detector.conditions import CONDITIONS

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "src" / "synthid_detector" / "patterns" / "patterns.json"
RESULTS = ROOT / "docs" / "RESULTS.md"
FPR_BUDGET = 0.01


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def load(path: Path) -> list[dict[str, Any]]:
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    out = []
    for r in rows:
        s = r.get("scores") or {}
        r["pce"] = max((v["pce"] for v in s.values()), default=0.0)
        r["z"] = max((v["z"] for v in s.values() if v["z"] is not None), default=-99.0)
        out.append(r)
    return out


def flagged(rows: list[dict[str, Any]], tp: float, tz: float) -> np.ndarray:
    return np.array([(r["pce"] > tp) or (r["z"] > tz) for r in rows], dtype=bool)


def choose(rows: list[dict[str, Any]]) -> tuple[float, float]:
    by: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        by[(r["kind"], r["condition"])].append(r)
    real = {c: by[("real", c)] for c in CONDITIONS}
    groups: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        if r["kind"] == "watermarked":
            groups[(r["group"], r["condition"])].append(r)
    best: tuple[float, float, float] | None = None
    for tz in np.arange(3.0, 10.01, 0.05):
        for tp in np.arange(30.0, 120.01, 0.5):
            if any(flagged(real[c], tp, tz).mean() > FPR_BUDGET for c in CONDITIONS):
                continue
            score = float(np.mean([flagged(g, tp, tz).mean() for g in groups.values()]))
            if best is None or score > best[0] + 1e-12:
                best = (score, float(tp), float(tz))
            break  # larger tp at this tz only lowers detection
    if best is None:
        raise SystemExit("no threshold pair keeps every condition within the budget")
    return best[1], best[2]


def table(rows: list[dict[str, Any]], tp: float, tz: float) -> str:
    groups: dict[str, dict[str, list[dict[str, Any]]]] = defaultdict(lambda: defaultdict(list))
    kinds: dict[str, str] = {}
    for r in rows:
        groups[r["group"]][r["condition"]].append(r)
        kinds[r["group"]] = r["kind"]
    order = sorted(groups, key=lambda g: ({"watermarked": 0, "other": 1, "real": 2}[kinds[g]], g))
    head = "| Images | Kind | n | " + " | ".join(CONDITIONS) + " |"
    lines = [head, "|---|---|---:|" + "---:|" * len(CONDITIONS)]

    def cell(rs: list[dict[str, Any]]) -> str:
        k = int(flagged(rs, tp, tz).sum())
        lo, hi = wilson(k, len(rs))
        return f"{100 * k / len(rs):.1f}% [{100 * lo:.1f}, {100 * hi:.1f}]"

    for g in order:
        n = len(groups[g]["none"])
        lines.append(
            f"| {g} | {kinds[g]} | {n} | "
            + " | ".join(cell(groups[g][c]) for c in CONDITIONS)
            + " |"
        )
    for kind in ("real", "other"):
        cells = []
        for c in CONDITIONS:
            rs = [r for r in rows if r["kind"] == kind and r["condition"] == c]
            cells.append(cell(rs))
        n = sum(1 for r in rows if r["kind"] == kind and r["condition"] == "none")
        lines.append(f"| **all {kind}** | {kind} | {n} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("scores")
    ap.add_argument("--write", action="store_true", help="update patterns.json and RESULTS.md")
    args = ap.parse_args()
    rows = [r for r in load(Path(args.scores)) if "abstained" not in r]
    tp, tz = choose(rows)
    tbl = table(rows, tp, tz)
    print(f"t_pce = {tp:g}, t_z = {tz:g}\n\n{tbl}")
    if args.write:
        m = json.loads(MANIFEST.read_text())
        m["thresholds"] = {
            "pce": tp,
            "z": round(tz, 2),
            "calibrated_on": "design set, docs/RESULTS.md (at most 1% of reals per condition)",
        }
        MANIFEST.write_text(json.dumps(m, indent=2) + "\n")
        text = RESULTS.read_text()
        start, end = "<!-- RESULTS:START -->", "<!-- RESULTS:END -->"
        a, b = text.index(start) + len(start), text.index(end)
        block = f"\nThresholds: PCE > {tp:g} or JPEG z > {tz:g}.\n\n{tbl}\n"
        RESULTS.write_text(text[:a] + block + text[b:])


if __name__ == "__main__":
    main()
