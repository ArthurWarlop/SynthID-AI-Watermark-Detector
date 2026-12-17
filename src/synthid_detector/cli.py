"""Command line: ``synthid-detector check``, ``patterns`` and ``build``."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from synthid_detector.build import pattern_template, save_pattern
from synthid_detector.detector import Detector
from synthid_detector.image import DOMAINS
from synthid_detector.patterns import load_patterns, sha256_file

EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}


def _check(args: argparse.Namespace) -> int:
    det = Detector(load_patterns(args.patterns), search=not args.no_search)
    found = False
    rows = []
    for name in args.images:
        try:
            res = det.detect(Path(name))
        except (OSError, ValueError) as e:
            print(f"{name}: error: {e}", file=sys.stderr)
            continue
        found |= res.detected
        if args.json:
            rows.append({"image": name, **res.to_dict()})
        elif res.abstained:
            print(f"{name}: no decision ({res.abstained})")
        elif res.detected:
            best = next(s for s in res.scores if s.pattern == res.pattern)
            z = f", z {best.z:.1f}" if best.z is not None else ""
            print(f"{name}: pattern found: {res.pattern} ({res.company}; PCE {best.pce:.0f}{z})")
        else:
            print(f"{name}: no known pattern found")
        if args.verbose and not args.json and not res.abstained:
            for s in res.scores:
                z = f"  z {s.z:6.2f}" if s.z is not None else ""
                print(f"    {s.pattern:12s} PCE {s.pce:9.1f} at scale {s.scale}{z}")
    if args.json:
        print(json.dumps(rows, indent=2))
    return 2 if found else 0


def _patterns(args: argparse.Namespace) -> int:
    ps = load_patterns(args.patterns)
    print(f"JPEG statistic threshold: z > {ps.z_threshold:g}")
    for p in ps.patterns:
        jpeg = ", JPEG statistic" if p.has_jpeg else ""
        t = ps.pce_threshold(p.id)
        print(f"{p.id:12s} {p.company:8s} {p.domain}{jpeg}, PCE > {t:g}: {', '.join(p.models)}")
    return 0


def _build(args: argparse.Namespace) -> int:
    folder = Path(args.folder)
    files = sorted(f for f in folder.iterdir() if f.suffix.lower() in EXTENSIONS)
    if len(files) < 50:
        print(f"warning: {len(files)} images; about 200 give a clear template", file=sys.stderr)
    template, n = pattern_template(files, args.domain)
    out = Path(args.out)
    save_pattern(out, template)
    entry = {
        "id": args.id,
        "company": args.company,
        "models": [m.strip() for m in args.models.split(",") if m.strip()],
        "domain": args.domain,
        "file": out.name,
        "sha256": sha256_file(out),
        "built_from": {"images": n, "folder": folder.name},
    }
    print(json.dumps(entry, indent=2))
    print("Add this entry to patterns.json and recalibrate the thresholds.", file=sys.stderr)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="synthid-detector",
        description="Offline detector of fixed SynthID-style watermark patterns (not by Google).",
    )
    parser.add_argument("--patterns", help="folder with patterns.json (default: shipped set)")
    sub = parser.add_subparsers(dest="command", required=True)
    c = sub.add_parser("check", help="check images for a known pattern")
    c.add_argument("images", nargs="+")
    c.add_argument("--json", action="store_true")
    c.add_argument("-v", "--verbose", action="store_true")
    c.add_argument("--no-search", action="store_true", help="skip the scale search (faster)")
    c.set_defaults(func=_check)
    p = sub.add_parser("patterns", help="list the known patterns")
    p.set_defaults(func=_patterns)
    b = sub.add_parser("build", help="learn a new pattern from a folder of images that carry it")
    b.add_argument("folder")
    b.add_argument("--id", required=True)
    b.add_argument("--company", required=True)
    b.add_argument("--models", required=True, help="comma-separated model names")
    b.add_argument("--domain", choices=sorted(DOMAINS), default="chroma_half")
    b.add_argument("--out", required=True, help="output .npz file")
    b.set_defaults(func=_build)
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
