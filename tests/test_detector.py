import re
import sys
from pathlib import Path

import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "app"))

from detector import LABELS, MODELS, Detector, draw

EXAMPLES = sorted((ROOT / "app/examples").glob("*.jpg"))


def to_label(path):
    plant, disease = path.stem.split("_", 1)
    return f"{plant.capitalize()} - {disease.replace('_', ' ')}"


def test_there_is_one_example_per_learned_class():
    assert {to_label(p) for p in EXAMPLES} == set(LABELS) - {"Apple - healthy"}


@pytest.mark.parametrize("model", MODELS)
def test_examples_are_recognised(model):
    detector = Detector(MODELS[model])
    for path in EXAMPLES:
        assert detector.detect(Image.open(path))[0][0] == to_label(path)


def test_label_count_matches_label_map():
    names = re.findall(r"name: '([^']+)'", (ROOT / "annotations/label_map.pbtxt").read_text())
    assert len(names) == len(LABELS)


def test_empty_image_and_drawing():
    blank = Image.new("RGB", (300, 200), "white")
    assert Detector(next(iter(MODELS.values()))).detect(blank) == []
    assert draw(blank, [(LABELS[1], 0.9, (0.1, 0.1, 0.9, 0.9))]).width == 600
