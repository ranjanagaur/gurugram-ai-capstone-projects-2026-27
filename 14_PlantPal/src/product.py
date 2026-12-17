"""PlantPal. Care notes are general reading. A photograph is not given a disease name."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src import shell, vision
from src.spec import SPEC

MENUS = [
    "Plant Health Dashboard",
    "Upload Plant Image",
    "AI Disease Detection",
    "Plant Identification",
    "Disease Library",
    "Treatment and Care Guidance",
    "Image History",
    "Model Evaluation",
    "Dataset Explorer",
    "Reports",
    "Model Settings",
    "About",
]

LIBRARY = [
    {
        "name": "General leaf spot",
        "signs": "Small dark spots on leaves. Many different fungi and bacteria look similar.",
        "care": "Remove badly affected leaves, avoid wetting the foliage, and ask a local horticulture officer before using a chemical.",
    },
    {
        "name": "Powdery mildew",
        "signs": "A white dusty coating on leaves. This description is for reading, not for matching a photo.",
        "care": "Improve air flow and remove the worst leaves. Confirm the problem with a person who can see the plant.",
    },
    {
        "name": "Nutrient stress",
        "signs": "Yellowing can come from water, light, or nutrients. Colour alone does not pick a cause.",
        "care": "Check water and light first. A soil test is more reliable than a photograph.",
    },
    {
        "name": "Healthy growth",
        "signs": "Even colour and new growth. A model is still not required to call a plant healthy.",
        "care": "Keep the watering and light steady for that species.",
    },
]


def main() -> None:
    shell.ensure_table(
        "plant_images",
        {"saved_at": "TEXT", "file_name": "TEXT", "sharpness": "REAL", "note": "TEXT", "data_origin": "TEXT"},
    )
    shell.launch(
        SPEC,
        [
            ("Plant Health Dashboard", dashboard),
            ("Upload Plant Image", upload_page),
            ("AI Disease Detection", detect),
            ("Plant Identification", identify),
            ("Disease Library", library),
            ("Treatment and Care Guidance", care),
            ("Image History", history),
            ("Model Evaluation", evaluation),
            ("Dataset Explorer", dataset),
            ("Reports", reports),
            ("Model Settings", model_settings),
            ("About", about),
        ],
    )


def images() -> pd.DataFrame:
    return shell.read_table("plant_images")


def dashboard(spec: dict) -> None:
    st.warning("No plant-disease model is loaded. A photograph is not diagnosed.")
    shell.kpis([("Images saved", str(len(images()))), ("Disease classes predicted", "0"), ("Library entries", str(len(LIBRARY)))])
    st.caption("The library is general reading. It is not the result of the last photograph.")


def upload_page(spec: dict) -> None:
    upload = st.file_uploader("Plant photograph", type=["jpg", "jpeg", "png", "webp"])
    if upload is None:
        st.caption("Use a clear photograph. The app will check that it opens and is large enough.")
        return
    image = vision.decode_bgr(upload.getvalue())
    ok, message = vision.validate_image(image)
    if not ok:
        st.error(message)
        return
    import cv2

    st.image(cv2.cvtColor(image, cv2.COLOR_BGR2RGB), use_column_width=True)
    features = vision.appearance_features(image)
    st.success("Image accepted. No species or disease was predicted.")
    st.json(features)
    note = st.text_input("Your note")
    if st.button("Save image record"):
        shell.insert_row(
            "plant_images",
            {
                "saved_at": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M"),
                "file_name": upload.name,
                "sharpness": features["sharpness"],
                "note": note.strip(),
                "data_origin": "student_photo",
            },
        )
        st.success("Saved. The note is yours, not a diagnosis.")


def detect(spec: dict) -> None:
    st.subheader("Disease detection")
    st.info(
        "A trained disease classifier is not in this project, so this page does not return a disease name or a confidence. "
        "Treat any plant problem as uncertain until a person who knows the crop has looked at it."
    )


def identify(spec: dict) -> None:
    st.subheader("Identification")
    st.info("Species identification is not supported. No plant-identification model was trained or downloaded.")


def library(spec: dict) -> None:
    st.subheader("Reading notes")
    st.caption("These notes are general and are not linked to an uploaded photograph.")
    for entry in LIBRARY:
        st.markdown(f"**{entry['name']}**")
        st.write(entry["signs"])


def care(spec: dict) -> None:
    st.subheader("Care guidance")
    st.warning("This is not a prescription and not a guaranteed treatment.")
    for entry in LIBRARY:
        st.markdown(f"**{entry['name']}.** {entry['care']}")


def history(spec: dict) -> None:
    shell.show_table(images(), file_name="plantpal_history.csv")


def evaluation(spec: dict) -> None:
    st.info("No accuracy is stated. A held-out plant-disease set was not used.")


def dataset(spec: dict) -> None:
    st.markdown("No PlantVillage or other labelled image set is stored in this project.")
    st.markdown(f"Local photo records: {len(images())}.")


def reports(spec: dict) -> None:
    lines = [
        "Disease predictions issued: 0.",
        "Species identifications issued: 0.",
        f"Photographs logged: {len(images())}.",
        "Library text is general guidance and is not a diagnosis.",
    ]
    for line in lines:
        st.markdown(f"- {line}")
    shell.pdf_download(spec, "PlantPal limits", lines, "plantpal_report.pdf")


def model_settings(spec: dict) -> None:
    st.write({"disease_model": "not loaded", "identification_model": "not loaded"})


def about(spec: dict) -> None:
    shell.settings_page(
        spec,
        [
            "Photographs are validated and stored as records only.",
            "Do not tell a gardener that the app has diagnosed a plant.",
        ],
    )
