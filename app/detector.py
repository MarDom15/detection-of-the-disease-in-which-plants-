"""Leaf disease detection with the TensorFlow Lite models of this project."""
from pathlib import Path

import numpy as np
from ai_edge_litert.interpreter import Interpreter
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
MODELS = {
    "320x320, batch 8 (fast)": ROOT / "Models/320x320_batch_8/model.tflite",
    "320x320, batch 4": ROOT / "Models/320x320_batch_4/model.tflite",
    "640x640, batch 8 (slower)": ROOT / "Models/640x640_batch_8/model.tflite",
}
# Same order as in annotations/label_map.pbtxt
LABELS = [
    "Apple - healthy",
    "Apple - black rot",
    "Apple - cedar apple rust",
    "Potato - healthy",
    "Potato - early blight",
    "Potato - late blight",
    "Tomato - bacterial spot",
    "Tomato - healthy",
    "Tomato - leaf mold",
]


class Detector:
    def __init__(self, model_path):
        self.model = Interpreter(str(model_path))
        self.model.allocate_tensors()
        self.input = self.model.get_input_details()[0]
        # Output names end with 0 (count), 1 (scores), 2 (classes) or 3 (boxes)
        self.output = {d["name"][-1]: d["index"] for d in self.model.get_output_details()}

    def detect(self, image, threshold=0.5):
        """Return (label, score, box) per leaf, best first. Box: ymin, xmin, ymax, xmax from 0 to 1."""
        size = self.input["shape"][1]
        pixels = np.asarray(image.convert("RGB").resize((size, size), Image.Resampling.BILINEAR), dtype=np.float32)
        self.model.set_tensor(self.input["index"], pixels[None] / 127.5 - 1)
        self.model.invoke()
        scores, classes, boxes = (self.model.get_tensor(self.output[k])[0].copy() for k in "123")
        return [
            (LABELS[int(c)], float(s), tuple(float(v) for v in np.clip(b, 0, 1)))
            for s, c, b in zip(scores, classes, boxes)
            if s >= threshold
        ]


def draw(image, detections):
    """Draw the boxes on a copy of the image."""
    image = image.convert("RGB")
    if image.width < 600:
        image = image.resize((600, round(600 * image.height / image.width)))
    canvas = ImageDraw.Draw(image)
    font = ImageFont.load_default(size=max(16, image.width // 35))
    for label, score, (top, left, bottom, right) in detections:
        color = "#2e7d32" if label.endswith("healthy") else "#c62828"
        x, y = left * image.width, top * image.height
        canvas.rectangle((x, y, right * image.width, bottom * image.height), outline=color, width=4)
        text = f"{label} {score:.0%}"
        canvas.rectangle(canvas.textbbox((x + 4, y + 4), text, font=font), fill=color)
        canvas.text((x + 4, y + 4), text, fill="white", font=font)
    return image
