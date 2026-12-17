"""Evaluate the TFLite models on annotations/test.record.

    pip install -r requirements.txt tensorflow
    python scripts/evaluate.py

Counts an image as correct when the best detection (score >= 0.5) has the right class.
"""
import io
import sys
from pathlib import Path

import numpy as np
import tensorflow as tf
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "app"))

from detector import LABELS, MODELS, Detector


def read_record(path):
    for raw in tf.data.TFRecordDataset(str(path)):
        feature = tf.train.Example.FromString(raw.numpy()).features.feature
        image = Image.open(io.BytesIO(feature["image/encoded"].bytes_list.value[0]))
        yield image, LABELS[feature["image/object/class/label"].int64_list.value[0] - 1]


if __name__ == "__main__":
    images = list(read_record(ROOT / "annotations/test.record"))
    for name, path in MODELS.items():
        detector = Detector(path)
        hits = {label: [] for label in LABELS}
        for image, label in images:
            found = detector.detect(image)
            hits[label].append(bool(found) and found[0][0] == label)
        print(f"\n{name}: {np.mean(sum(hits.values(), [])):.1%} of {len(images)} images correct")
        for label, values in hits.items():
            print(f"  {label:26s} {np.mean(values):.0%}")
