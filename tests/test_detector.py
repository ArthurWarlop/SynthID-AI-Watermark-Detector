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
from synthid_detector.conditions import CONDITIONS, apply
from synthid_detector.correlate import pce, phase_pce, spectrum
from synthid_detector.image import HALF, SIZE, blur, chroma_half, normalise, rgb_half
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
    assert ps.pce_threshold > 20


def test_cli_lists_patterns(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["patterns"]) == 0
    assert "google-b" in capsys.readouterr().out
