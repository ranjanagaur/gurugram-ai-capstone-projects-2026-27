"""Checks that do not need a browser: menus, image rule, and the civic classifier."""

from __future__ import annotations

import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAPSTONE = ROOT / "shared_resources" / "capstone"
sys.path.insert(0, str(CAPSTONE))

import civic_nlp
import vision


def test_every_project_has_twelve_menus():
    for project in sorted(ROOT.iterdir()):
        if not (project.is_dir() and project.name[:2].isdigit() and not project.name.startswith("99")):
            continue
        product = (project / "src" / "product.py").read_text(encoding="utf-8")
        menus = []
        for node in ast.parse(product).body:
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id == "MENUS" and isinstance(node.value, ast.List):
                        menus = [element.value for element in node.value.elts]
        assert len(menus) == 12, project.name
        assert len(set(menus)) == 12, project.name


def test_road_rule_on_drawn_shapes():
    images = vision.synthetic_road_images()
    pothole = vision.road_inspect(images["pothole_shape"])["label"]
    crack = vision.road_inspect(images["crack_shape"])["label"]
    plain = vision.road_inspect(images["plain"])["label"]
    assert "pothole" in pothole
    assert "crack" in crack or "uncertain" in crack or "no clear" in crack
    assert "pothole" not in plain


def test_dust_index_is_not_a_pm_claim():
    image = vision.synthetic_road_images()["plain"]
    result = vision.visual_dust(image)
    assert "PM2.5" in result["note"]
    assert 0 <= result["visual_dust_index"] <= 100


def test_ndvi_needs_matching_shapes():
    import numpy as np

    red = np.array([[10, 20], [30, 40]], dtype=float)
    nir = np.array([[40, 20], [10, 80]], dtype=float)
    stats = vision.ndvi_stats(red, nir)
    assert stats["pixels"] == 4
    assert -1 <= stats["mean_ndvi"] <= 1


def test_civic_model_reports_a_real_split():
    metrics = civic_nlp.train(force=True)
    assert 0 < metrics["test_accuracy"] <= 1
    assert metrics["test_rows"] > 0
    assert "not complaints submitted" in metrics["limitation"]
    water = civic_nlp.classify("no water in the tap since morning")
    assert water["category"] == "water"
    assert water["confidence"] > 0
