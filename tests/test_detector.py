"""Tests on synthetic images only: no network, no datasets, no real watermark.

The synthetic "pattern" is random noise made up for these tests; it has nothing to do with SynthID.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from synthid_detector import Detector, load_patterns
from synthid_detector.build import pattern_template, remove_periodic, save_pattern
from synthid_detector.cli import main
from synthid_detector.conditions import ALL_CONDITIONS, CONDITIONS, SOURCE_JPEG, apply
from synthid_detector.correlate import (
    combined_pce,
    grid_standardised,
    notch_block_lines,
    pce,
    phase_pce,
    spectrum,
    whitened_spectrum,
)
from synthid_detector.image import (
    HALF,
    SIZE,
    blur,
    chroma_half,
    normalise,
    rgb_half,
    trim_border,
)
from synthid_detector.patterns import sha256_file

RNG = np.random.default_rng(0)
PATTERN = RNG.standard_normal((SIZE // 2, SIZE // 2, 3)).astype(np.float32)


def content(seed: int, size: int = SIZE) -> np.ndarray:
    r = np.random.default_rng(seed)
    low = r.uniform(40, 215, (8, 8, 3)).astype(np.uint8)
    img = np.asarray(
        Image.fromarray(low).resize((size, size), Image.Resampling.BICUBIC), np.float32
    )
    return img + r.normal(0, 3, img.shape)


def marked(seed: int) -> np.ndarray:
    up = np.repeat(np.repeat(PATTERN, 2, 0), 2, 1)
    return np.clip(content(seed) + 4.0 * up, 0, 255).astype(np.uint8)


def plain(seed: int) -> np.ndarray:
    return np.clip(content(seed), 0, 255).astype(np.uint8)


@pytest.fixture(scope="module")
def synthetic_set(tmp_path_factory: pytest.TempPathFactory) -> Path:
    folder = tmp_path_factory.mktemp("patterns")
    template, n = pattern_template((marked(s) for s in range(12)), "rgb_half")
    assert n == 12
    save_pattern(folder / "test.npz", template)
    manifest = {
        "format": 1,
        "thresholds": {"pce": 60.0, "z": 99.0},
        "patterns": [
            {
                "id": "test",
                "company": "Test",
                "models": ["synthetic"],
                "domain": "rgb_half",
                "file": "test.npz",
                "sha256": sha256_file(folder / "test.npz"),
            }
        ],
    }
    (folder / "patterns.json").write_text(json.dumps(manifest))
    return folder


def test_domains_have_the_right_shapes() -> None:
    frame = normalise(plain(1)[:700, :900])
    assert frame.shape == (SIZE, SIZE, 3)
    assert chroma_half(frame).shape == (2, HALF, HALF)
    assert rgb_half(frame).shape == (3, HALF, HALF)


def test_blur_keeps_a_constant_image() -> None:
    x = np.full((1, 32, 32), 7.0, np.float32)
    assert np.allclose(blur(x, 1.0), 7.0, atol=1e-4)


def test_remove_periodic_leaves_no_grid() -> None:
    t = np.tile(RNG.standard_normal((1, 8, 8)).astype(np.float32), (1, 8, 8))
    assert np.abs(remove_periodic(t)).max() < 1e-5


def test_pce_is_high_for_a_shifted_copy_and_low_for_noise() -> None:
    t = RNG.standard_normal((1, 64, 64)).astype(np.float32)
    conj = np.conj(spectrum(t))
    assert phase_pce(np.roll(t, (5, 9), axis=(1, 2)), conj) > 1000
    assert phase_pce(RNG.standard_normal((1, 64, 64)).astype(np.float32), conj) < 60
    assert pce(-np.ones((16, 16), np.float32)) == 0.0


def test_detects_the_synthetic_pattern(synthetic_set: Path) -> None:
    det = Detector(load_patterns(synthetic_set), search=False)
    assert det.detect(marked(100)).detected
    assert not det.detect(plain(101)).detected


def test_search_finds_a_crop(synthetic_set: Path) -> None:
    det = Detector(load_patterns(synthetic_set), search=True, step=0.01)
    crop = apply(marked(102), "crop", "a")
    assert det.detect(crop).detected


def test_small_images_are_not_decided(synthetic_set: Path) -> None:
    res = Detector(load_patterns(synthetic_set)).detect(plain(3)[:100, :100])
    assert res.abstained and not res.detected


def test_a_tampered_pattern_file_is_refused(synthetic_set: Path, tmp_path: Path) -> None:
    for f in synthetic_set.iterdir():
        (tmp_path / f.name).write_bytes(f.read_bytes())
    (tmp_path / "test.npz").write_bytes((tmp_path / "test.npz").read_bytes() + b"x")
    with pytest.raises(ValueError, match="SHA-256"):
        load_patterns(tmp_path)


def test_conditions_change_the_image_as_described() -> None:
    img = plain(4)[:400, :600]
    out = {c: apply(img, c, "k") for c in CONDITIONS}
    assert out["none"] is img
    assert out["half"].shape == (200, 300, 3)
    assert out["crop"].shape[0] < 400
    assert out["screenshot"].shape[0] > out["screenshot"].shape[1] * 400 / 600
    assert np.array_equal(apply(img, "crop", "k"), out["crop"])


def test_shipped_patterns_load_and_verify() -> None:
    ps = load_patterns()
    ids = {p.id for p in ps.patterns}
    assert {"google-a", "google-b", "openai-a"} <= ids
    assert min(ps.pce_thresholds.values()) > 20


def test_cli_lists_patterns(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["patterns"]) == 0
    assert "google-b" in capsys.readouterr().out


def _with_manifest(src: Path, dst: Path, **changes: object) -> Path:
    for f in src.iterdir():
        (dst / f.name).write_bytes(f.read_bytes())
    m = json.loads((dst / "patterns.json").read_text())
    for k, v in changes.items():
        if k == "thresholds":
            m["thresholds"] = v
        else:
            m["patterns"][0][k] = v
    (dst / "patterns.json").write_text(json.dumps(m))
    return dst


def test_trim_border_removes_flat_bars_only() -> None:
    img = plain(5)[:300, :400]
    framed = np.full((330, 410, 3), 128, np.uint8)
    framed[25:325, 4:404] = img
    assert np.array_equal(trim_border(framed), img)
    assert trim_border(img).shape == img.shape
    flat = np.full((64, 64, 3), 9, np.uint8)
    assert trim_border(flat).shape == flat.shape


def test_combined_pce_adds_a_second_map() -> None:
    t = RNG.standard_normal((1, 64, 64)).astype(np.float32)
    conj = np.conj(spectrum(t))
    x = np.roll(t, (3, 7), axis=(1, 2)) + RNG.standard_normal((1, 64, 64)).astype(np.float32)
    white = whitened_spectrum(x)
    alone = combined_pce(white, conj, (64, 64))
    assert alone == pytest.approx(phase_pce(x, conj), rel=1e-4)
    both = combined_pce(white, conj, (64, 64), spectrum(x), conj)
    assert both > 0


def test_source_jpeg_conditions_reencode_first() -> None:
    img = plain(6)[:256, :256]
    assert len(ALL_CONDITIONS) == 2 * len(CONDITIONS)
    out = apply(img, SOURCE_JPEG + "none", "k")
    assert out.shape == img.shape and not np.array_equal(out, img)


def test_per_pattern_thresholds(synthetic_set: Path, tmp_path: Path) -> None:
    ps = load_patterns(
        _with_manifest(synthetic_set, tmp_path, thresholds={"pce": {"test": 55.0}, "z": 9.0})
    )
    assert ps.pce_threshold("test") == 55.0
    with pytest.raises(ValueError, match="no PCE threshold"):
        load_patterns(
            _with_manifest(synthetic_set, tmp_path, thresholds={"pce": {"x": 1.0}, "z": 9.0})
        )


def test_native_grid_finds_crops_and_rescaled_copies(synthetic_set: Path, tmp_path: Path) -> None:
    det = Detector(load_patterns(_with_manifest(synthetic_set, tmp_path, native_grid=True)))
    crop = marked(103)[101:871, 57:900]
    hit = next(s for s in det.scores(crop) if s.pattern == "test")  # type: ignore[union-attr]
    assert hit.detected and hit.native == "1024x1024"
    small = np.asarray(Image.fromarray(marked(104)).resize((700, 700), Image.Resampling.BILINEAR))
    shot = np.full((730, 700, 3), 200, np.uint8)
    shot[30:] = small
    hit = next(s for s in det.scores(shot) if s.pattern == "test")  # type: ignore[union-attr]
    assert hit.detected and hit.native == "1024x1024 rescaled"


def test_native_grid_finds_crops_of_wide_images(synthetic_set: Path, tmp_path: Path) -> None:
    det = Detector(load_patterns(_with_manifest(synthetic_set, tmp_path, native_grid=True)))
    w, h = 1376, 768  # Nano Banana 2 and Pro at 16:9: the pattern is stretched to the frame
    up = np.repeat(np.repeat(PATTERN, 2, 0), 2, 1)
    wide = np.stack(
        [
            np.asarray(Image.fromarray(up[..., c]).resize((w, h), Image.Resampling.BILINEAR))
            for c in range(3)
        ],
        -1,
    )
    img = np.clip(content(105, w)[:h] + 4.0 * wide, 0, 255).astype(np.uint8)
    crop = img[83:701, 131:1190]
    hit = next(s for s in det.scores(crop) if s.pattern == "test")  # type: ignore[union-attr]
    assert hit.detected and hit.native == f"{w}x{h}"


def test_block_grid_notch_and_standardisation() -> None:
    f = np.ones((64, 33), np.complex64)
    n = notch_block_lines(f, (64, 64))
    assert n[0, 5] == 0 and n[8, 5] == 0 and n[5, 8] == 0 and n[5, 5] == 1
    c = RNG.standard_normal((64, 64)).astype(np.float32)
    c[::8, ::8] += 50.0
    g = grid_standardised(c)
    assert abs(float(g[::8, ::8].mean())) < 1e-4
    assert float(g[::8, ::8].std()) == pytest.approx(1.0, rel=1e-3)
