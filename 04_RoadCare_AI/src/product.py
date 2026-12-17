"""RoadCare AI. Upload, rule-based inspection, save, map, and report."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src import shell, vision
from src.spec import SPEC

MENUS = [
    "Infrastructure Dashboard",
    "Road Inspection",
    "Upload Road Image",
    "AI Damage Detection",
    "Damage Classification",
    "Road Condition Map",
    "Severity Analysis",
    "Repair Priority",
    "Inspection History",
    "Reports",
    "Model Performance",
    "Settings",
]

TABLE = "inspections"
COLUMNS = {
    "saved_at": "TEXT",
    "file_name": "TEXT",
    "label": "TEXT",
    "confidence": "REAL",
    "severity": "TEXT",
    "repair_priority": "INTEGER",
    "pothole_score": "REAL",
    "crack_score": "REAL",
    "zone": "TEXT",
    "latitude": "REAL",
    "longitude": "REAL",
    "notes": "TEXT",
    "method": "TEXT",
    "data_origin": "TEXT",
}


def main() -> None:
    shell.ensure_table(TABLE, COLUMNS)
    shell.launch(
        SPEC,
        [
            ("Infrastructure Dashboard", dashboard),
            ("Road Inspection", inspection),
            ("Upload Road Image", upload_page),
            ("AI Damage Detection", detect),
            ("Damage Classification", classes),
            ("Road Condition Map", condition_map),
            ("Severity Analysis", severity),
            ("Repair Priority", priority),
            ("Inspection History", history),
            ("Reports", reports),
            ("Model Performance", performance),
            ("Settings", settings),
        ],
    )


def records() -> pd.DataFrame:
    return shell.read_table(TABLE)


def _zones() -> pd.DataFrame:
    return shell.load_csv("data/processed/sampling_zones.csv")


def _inspect_upload():
    upload = st.file_uploader("Road photograph", type=["jpg", "jpeg", "png", "webp"], key="road_photo")
    if upload is None:
        return None, None
    image = vision.decode_bgr(upload.getvalue())
    ok, message = vision.validate_image(image)
    if not ok:
        st.error(message)
        return None, None
    import cv2

    result, marked = vision.annotate_road(image)
    st.image(cv2.cvtColor(marked, cv2.COLOR_BGR2RGB), use_column_width=True)
    st.caption("Orange outlines are dark patches. Yellow lines are long edges. Both come from the rule, not from a trained detector.")
    return upload.name, result


def _show_result(result: dict) -> None:
    shell.kpis(
        [
            ("Label", result["label"]),
            ("Rule confidence", f"{result['confidence']:.2f}"),
            ("Severity", result["severity"]),
            ("Repair priority", str(result["repair_priority"])),
        ]
    )
    st.warning(result["disclaimer"])


def _save_form(file_name: str, result: dict) -> None:
    zones = _zones()
    names = ["Coordinates not verified"] + (zones["zone"].astype(str).tolist() if not zones.empty else [])
    zone = st.selectbox("Sampling zone, if you know where the photo was taken", names)
    latitude = longitude = None
    if zone != "Coordinates not verified" and not zones.empty:
        row = zones[zones["zone"] == zone].iloc[0]
        latitude, longitude = float(row["latitude"]), float(row["longitude"])
        st.caption(f"The map will use the sampling centre {latitude:.4f}, {longitude:.4f}, not a surveyed chainage.")
    notes = st.text_input("Note")
    if st.button("Save inspection"):
        shell.insert_row(
            TABLE,
            {
                "saved_at": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M"),
                "file_name": file_name,
                "label": result["label"],
                "confidence": result["confidence"],
                "severity": result["severity"],
                "repair_priority": result["repair_priority"],
                "pothole_score": result["pothole_score"],
                "crack_score": result["crack_score"],
                "zone": "" if zone == "Coordinates not verified" else zone,
                "latitude": latitude,
                "longitude": longitude,
                "notes": notes,
                "method": result["method"],
                "data_origin": "student_photo_rule",
            },
        )
        st.success("Inspection saved in database/local.db on this computer.")


def dashboard(spec: dict) -> None:
    st.subheader("Start with a photograph")
    name, result = _inspect_upload()
    if result:
        _show_result(result)
        _save_form(name, result)
    frame = records()
    st.subheader("Inspections saved on this computer")
    if frame.empty:
        st.info("No inspection has been saved yet. Upload a road photograph to run the rule and store a record.")
        return
    shell.kpis(
        [
            ("Inspections", str(len(frame))),
            ("High severity", str((frame["severity"] == "high").sum())),
            ("With a zone", str(frame["zone"].replace("", pd.NA).notna().sum())),
        ]
    )
    counts = frame["label"].value_counts()
    shell.bar_chart(spec, counts.index, counts.values, "Saved labels")
    st.caption(vision.DISCLAIMER)


def inspection(spec: dict) -> None:
    st.subheader("Inspect one photograph")
    name, result = _inspect_upload()
    if result:
        _show_result(result)
        _save_form(name, result)


def upload_page(spec: dict) -> None:
    st.subheader("Check the file before the rule runs")
    upload = st.file_uploader("Photograph", type=["jpg", "jpeg", "png", "webp"], key="validate_only")
    if upload is None:
        st.caption("Accepted types: jpg, jpeg, png, webp. Minimum size 64 by 64 pixels.")
        return
    image = vision.decode_bgr(upload.getvalue())
    ok, message = vision.validate_image(image)
    if ok:
        st.success(message)
        features = vision.appearance_features(image)
        shell.kpis([(key, str(value)) for key, value in features.items()][:4])
    else:
        st.error(message)


def detect(spec: dict) -> None:
    st.subheader("Rule-based damage reading")
    name, result = _inspect_upload()
    if result:
        _show_result(result)
        st.write(
            {
                "pothole_score": result["pothole_score"],
                "crack_score": result["crack_score"],
                "sharpness": result["sharpness"],
                "method": result["method"],
            }
        )
        _save_form(name, result)


def classes(spec: dict) -> None:
    st.subheader("Labels this rule can return")
    st.markdown(
        "- **pothole-like dark patch** — a compact dark region.\n"
        "- **crack-like linear mark** — a long thin edge.\n"
        "- **no clear defect** — neither score passed the cutoff.\n"
        "- **uncertain — image too soft** — the photo is too blurred to read."
    )
    st.warning("These are the only labels the rule uses. It does not know patch, rutting, or a repaired road unless the scores happen to look like a dark patch or a line.")
    frame = records()
    if not frame.empty:
        counts = frame["label"].value_counts()
        shell.bar_chart(spec, counts.index, counts.values, "Labels already saved")


def condition_map(spec: dict) -> None:
    frame = records()
    st.subheader("Saved inspections that have a sampling zone")
    if frame.empty or frame["latitude"].dropna().empty:
        st.info("Save an inspection and choose a sampling zone to place it on the map. The point is the zone centre, not a surveyed location.")
        return
    shell.map_points(
        spec,
        frame,
        popup_cols=["file_name", "label", "severity", "zone", "repair_priority"],
        value_col="repair_priority",
    )


def severity(spec: dict) -> None:
    frame = records()
    st.subheader("Severity of saved inspections")
    if frame.empty:
        st.info("Severity appears after an inspection is saved.")
        return
    counts = frame["severity"].value_counts()
    shell.bar_chart(spec, counts.index, counts.values, "Severity")
    shell.show_table(frame[["saved_at", "file_name", "label", "severity", "confidence", "zone"]], file_name="roadcare_severity.csv")


def priority(spec: dict) -> None:
    frame = records()
    st.subheader("Repair priority")
    st.caption("Priority is 3 for high, 2 for moderate, 1 for low, and 0 when the rule finds nothing. It is not a works order.")
    if frame.empty:
        st.info("No inspections saved.")
        return
    ranked = frame.sort_values(["repair_priority", "confidence"], ascending=False)
    shell.show_table(ranked[["saved_at", "file_name", "label", "severity", "repair_priority", "zone"]], file_name="roadcare_priority.csv")


def history(spec: dict) -> None:
    st.subheader("Inspection history")
    shell.show_table(records(), file_name="roadcare_history.csv")


def reports(spec: dict) -> None:
    frame = records()
    lines = [
        f"Saved inspections: {len(frame)}",
        vision.DISCLAIMER,
        "Points on the map use the sampling-zone centre when one was chosen.",
    ]
    if not frame.empty:
        for label, count in frame["label"].value_counts().items():
            lines.append(f"{label}: {count}")
    st.subheader("Inspection report")
    for line in lines:
        st.markdown(f"- {line}")
    shell.pdf_download(spec, "Road inspection summary", lines, "roadcare_report.pdf")
    if not frame.empty:
        shell.show_table(frame, file_name="roadcare_report.csv")


def performance(spec: dict) -> None:
    st.subheader("What was measured")
    st.warning(vision.DISCLAIMER + " No accuracy on real road photographs is stated, because no labelled road-photo set was held out.")
    images = vision.synthetic_road_images()
    rows = []
    for name, image in images.items():
        result = vision.road_inspect(image)
        rows.append({"synthetic_shape": name, "label": result["label"], "confidence": result["confidence"]})
    st.markdown("**Self-check on drawn shapes, not on roads**")
    shell.show_table(pd.DataFrame(rows), file_name="roadcare_shape_check.csv")
    st.caption("A dark ellipse and a set of lines are drawn on noise so the rule can be seen to fire. Passing this check is not a road-survey accuracy.")


def settings(spec: dict) -> None:
    shell.settings_page(
        spec,
        [
            "Inspections are stored in database/local.db.",
            "The damage label is a classical image rule, not a trained detector.",
            "No GMDA pavement inventory is connected.",
        ],
    )
