from pathlib import Path

import streamlit as st
from PIL import Image, ImageOps

from detector import MODELS, Detector, draw

EXAMPLES = sorted((Path(__file__).parent / "examples").glob("*.jpg"))

st.set_page_config(page_title="SmartPlantVision", page_icon="🌱")
st.title("🌱 SmartPlantVision")
st.write("Detects diseases on apple, potato and tomato leaves. Use one leaf on a plain background.")


@st.cache_resource
def get_detector(name):
    return Detector(MODELS[name])


source = st.radio("Image", ["Example", "Upload", "Camera"], horizontal=True)
if source == "Example":
    file = st.selectbox("Example", EXAMPLES, format_func=lambda p: p.stem.replace("_", " "))
elif source == "Upload":
    file = st.file_uploader("Leaf photo", type=["jpg", "jpeg", "png"])
else:
    file = st.camera_input("Leaf photo")

with st.expander("Settings"):
    model_name = st.selectbox("Model", list(MODELS))
    threshold = st.slider("Minimum score", 0.1, 0.9, 0.5, 0.05)

if file:
    image = ImageOps.exif_transpose(Image.open(file))
    detections = get_detector(model_name).detect(image, threshold)
    st.image(draw(image, detections))
    if not detections:
        st.info("No leaf found. Try another photo or a lower minimum score.")
    for label, score, _ in detections:
        (st.success if label.endswith("healthy") else st.warning)(f"{label}: score {score:.0%}")

st.caption(
    "Known limit: the models did not learn healthy apple leaves and often report a disease on them. "
    "Student project, not a replacement for expert advice."
)
