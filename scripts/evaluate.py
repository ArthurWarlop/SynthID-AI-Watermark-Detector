"""Score a list of images under the test conditions, without early exit, into JSON lines.
With ``--source-jpeg``, also under the same conditions applied to JPEG-stored copies.

Input: a JSON-lines file of {"group": ..., "kind": "real" | "watermarked" | "other", "path": ...}.
Output: one line per image and condition with every pattern's PCE, scale and z.
Already-scored (path, condition) pairs are skipped, so a run can be resumed.

    uv run python scripts/evaluate.py items.jsonl scores.jsonl --workers 3
"""

from __future__ import annotations

import argparse
import json
from multiprocessing import Pool
from pathlib import Path
from typing import Any

from synthid_detector.conditions import ALL_CONDITIONS, CONDITIONS, apply
from synthid_detector.detector import Detector
from synthid_detector.image import load_rgb

_DET: list[Detector] = []


def _init() -> None:
    _DET.append(Detector(early_exit=False))


def _work(item: dict[str, Any]) -> list[dict[str, Any]]:
    rgb = load_rgb(Path(item["path"]))
    out = []
    for cond in item["conditions"]:
        res = _DET[0].scores(apply(rgb, cond, item["path"]))
        row = {k: item[k] for k in ("group", "kind", "path")} | {"condition": cond}
        if isinstance(res, str):
            row["abstained"] = res
        else:
            row["scores"] = {
                s.pattern: {"pce": s.pce, "scale": s.scale, "native": s.native, "z": s.z}
                for s in res
            }
        out.append(row)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("items")
    ap.add_argument("out")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--source-jpeg", action="store_true", help="also the src95+ conditions")
    args = ap.parse_args()
    done: set[tuple[str, str]] = set()
    out = Path(args.out)
    if out.exists():
        for line in out.read_text().splitlines():
            r = json.loads(line)
            done.add((r["path"], r["condition"]))
    items = []
    for line in Path(args.items).read_text().splitlines():
        it = json.loads(line)
        conds = ALL_CONDITIONS if args.source_jpeg else CONDITIONS
        todo = [c for c in conds if (it["path"], c) not in done]
        if todo:
            items.append(it | {"conditions": todo})
    with out.open("a") as f, Pool(args.workers, initializer=_init, maxtasksperchild=50) as pool:
        for rows in pool.imap_unordered(_work, items, chunksize=1):
            for r in rows:
                f.write(json.dumps(r) + "\n")
            f.flush()


if __name__ == "__main__":
    main()
