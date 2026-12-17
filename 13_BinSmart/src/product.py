"""BinSmart. Photographs can be measured. A waste class is not assigned, because no model was trained."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src import shell, vision
from src.spec import SPEC

MENUS = [
    "Vision Dashboard",
    "Image Classification",
    "Image Upload",
    "Classification Results",
    "Waste Category Explorer",
    "Model Confidence",
    "Batch Image Analysis",
    "Model Evaluation",
    "Dataset Explorer",
    "Reports",
    "Model Settings",
    "About",
]

SUPPORTED: list[str] = []


def main() -> None:
    shell.ensure_table(
        "image_log",
        {
            "saved_at": "TEXT",
            "file_name": "TEXT",
            "sharpness": "REAL",
            "edge_share": "REAL",
            "mean_red": "REAL",
            "mean_green": "REAL",
            "mean_blue": "REAL",
            "assigned_category": "TEXT",
            "data_origin": "TEXT",
        },
    )
    shell.launch(
        SPEC,
        [
            ("Vision Dashboard", dashboard),
            ("Image Classification", classify),
            ("Image Upload", upload_page),
            ("Classification Results", results),
            ("Waste Category Explorer", categories),
            ("Model Confidence", confidence),
            ("Batch Image Analysis", batch),
            ("Model Evaluation", evaluation),
            ("Dataset Explorer", dataset),
            ("Reports", reports),
            ("Model Settings", model_settings),
            ("About", about),
        ],
    )


def log() -> pd.DataFrame:
    return shell.read_table("image_log")


def _measure(upload):
    image = vision.decode_bgr(upload.getvalue())
    ok, message = vision.validate_image(image)
    if not ok:
        st.error(message)
        return None
    import cv2

    st.image(cv2.cvtColor(image, cv2.COLOR_BGR2RGB), use_column_width=True)
    return vision.appearance_features(image) | {"file_name": upload.name}


def _save(features: dict, assigned: str) -> None:
    shell.insert_row(
        "image_log",
        {
            "saved_at": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M"),
            "file_name": features["file_name"],
            "sharpness": features["sharpness"],
            "edge_share": features["edge_share"],
            "mean_red": features["mean_red"],
            "mean_green": features["mean_green"],
            "mean_blue": features["mean_blue"],
            "assigned_category": assigned,
            "data_origin": "student_measurement",
        },
    )


def dashboard(spec: dict) -> None:
    st.warning("Supported automatic categories: none. No labelled waste-image model is loaded.")
    frame = log()
    shell.kpis([("Measured images", str(len(frame))), ("Categories the model can name", "0")])
    if not frame.empty:
        counts = frame["assigned_category"].fillna("not labelled").value_counts()
        shell.bar_chart(spec, counts.index, counts.values, "Labels a person typed")


def classify(spec: dict) -> None:
    st.subheader("Classification")
    st.info("This build does not classify waste. TrashNet was not downloaded as a licensed training set, so paper, plastic, metal, glass, and organic are not model outputs.")
    upload = st.file_uploader("Photograph", type=["jpg", "jpeg", "png", "webp"], key="one")
    if upload is None:
        return
    features = _measure(upload)
    if features:
        st.json({key: value for key, value in features.items() if key != "file_name"})
        assigned = st.selectbox("If you want to store your own label", ["not labelled", "paper", "plastic", "metal", "glass", "organic", "other"])
        st.caption("The label in that list is yours. The model did not choose it.")
        if st.button("Save measurement"):
            _save(features, assigned)
            st.success("Saved.")


def upload_page(spec: dict) -> None:
    st.subheader("Preprocess check")
    upload = st.file_uploader("Photograph", type=["jpg", "jpeg", "png", "webp"], key="check")
    if upload is None:
        st.caption("The file must decode as an image and be at least 64 pixels on each side.")
        return
    features = _measure(upload)
    if features:
        st.success("The image passed validation. Features were calculated. No class was predicted.")
        shell.kpis([(key, str(features[key])) for key in ("sharpness", "edge_share", "contrast") if key in features])


def results(spec: dict) -> None:
    st.subheader("Saved measurements")
    st.caption("A category column is filled only when someone chose a label. Empty or 'not labelled' means the model did not decide.")
    shell.show_table(log(), file_name="binsmart_results.csv")


def categories(spec: dict) -> None:
    st.subheader("What can be claimed")
    st.markdown("Automatic categories supported by a trained model: **none**.")
    st.markdown("You may still type a label when you save a measurement. That label is a student observation, not a prediction.")
    frame = log()
    if not frame.empty:
        counts = frame["assigned_category"].fillna("not labelled").value_counts()
        shell.bar_chart(spec, counts.index, counts.values, "Labels people saved")


def confidence(spec: dict) -> None:
    st.subheader("Confidence")
    st.info("There is no class probability to show, because no classifier was trained. Sharpness is a focus measurement, not a confidence in a waste type.")
    frame = log()
    if not frame.empty:
        shell.show_table(frame[["saved_at", "file_name", "sharpness", "assigned_category"]], file_name="binsmart_sharpness.csv")


def batch(spec: dict) -> None:
    st.subheader("Several photographs")
    uploads = st.file_uploader("Images", type=["jpg", "jpeg", "png", "webp"], accept_multiple_files=True)
    if not uploads:
        return
    rows = []
    for upload in uploads:
        image = vision.decode_bgr(upload.getvalue())
        ok, message = vision.validate_image(image)
        if not ok:
            rows.append({"file_name": upload.name, "status": message})
            continue
        features = vision.appearance_features(image)
        features["file_name"] = upload.name
        features["status"] = "measured, not classified"
        features["predicted_category"] = "unsupported"
        rows.append(features)
        _save(features, "not labelled")
    st.success("Measurements saved. No waste category was predicted.")
    shell.show_table(pd.DataFrame(rows), file_name="binsmart_batch.csv")


def evaluation(spec: dict) -> None:
    st.subheader("Evaluation")
    st.info("Accuracy, precision, and a confusion matrix are not reported. They need a held-out set of labelled waste photographs, and that set is not in this project.")


def dataset(spec: dict) -> None:
    st.subheader("Dataset")
    st.markdown("No public waste-image collection was stored here.")
    st.markdown(f"Local measurement rows: {len(log())}.")
    shell.show_table(log(), file_name="binsmart_dataset_log.csv")


def reports(spec: dict) -> None:
    lines = [
        "Automatic waste categories supported: none.",
        f"Images measured on this computer: {len(log())}",
        "Colour and edge features are not a recycling class.",
    ]
    st.subheader("Report")
    for line in lines:
        st.markdown(f"- {line}")
    shell.pdf_download(spec, "Vision log", lines, "binsmart_report.pdf")


def model_settings(spec: dict) -> None:
    st.subheader("Model settings")
    st.write({"trained_categories": SUPPORTED, "classifier_file": "not saved"})
    st.caption("Add a model only after it is trained on labelled images and a confusion matrix can be shown.")


def about(spec: dict) -> None:
    shell.settings_page(
        spec,
        [
            "This application measures uploaded photographs and stores the measurements in database/local.db.",
            "It does not name a waste category unless a person types one.",
        ],
    )
