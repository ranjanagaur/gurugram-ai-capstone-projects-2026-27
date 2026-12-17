
import numpy as np
import streamlit as st

WARNING = 'This page does not name a disease. PlantVillage-style models need their own labeled test set before a class percentage is meaningful, and even then a field photograph can fool them.'

def lab():
    st.warning(WARNING)
    upload = st.file_uploader("Photograph", type=["jpg", "jpeg", "png", "webp"])
    if upload is None:
        st.info("Upload a photograph to measure it. No class will be assigned automatically.")
        return
    import cv2
    raw = np.frombuffer(upload.getvalue(), dtype=np.uint8)
    image = cv2.imdecode(raw, cv2.IMREAD_COLOR)
    if image is None:
        st.error("That file could not be read as an image.")
        return
    st.image(cv2.cvtColor(image, cv2.COLOR_BGR2RGB), use_container_width=True)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    sharpness = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    edges = cv2.Canny(gray, 80, 160)
    edge_share = float((edges > 0).mean())
    mean_bgr = image.mean(axis=(0, 1))
    left, mid, right = st.columns(3)
    left.metric("Sharpness", f"{sharpness:.1f}")
    mid.metric("Edge share", f"{edge_share:.3f}")
    right.metric("Mean green channel", f"{mean_bgr[1]:.1f}")
    st.caption("Sharpness is the variance of the Laplacian. Edge share is the fraction of pixels marked by a Canny edge detector. Neither number is a class label.")

def attach(spec):
    spec["lab_fn"] = lab
