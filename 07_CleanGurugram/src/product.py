"""CleanGurugram. Mapped bins come from OpenStreetMap. Photographs are student reports."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src import shell, vision
from src.spec import SPEC

MENUS = [
    "Waste Overview",
    "Waste Hotspot Map",
    "Waste Category Analysis",
    "Collection Monitoring",
    "Area Comparison",
    "Waste Trends",
    "Image-Based Reporting",
    "Hotspot Prediction",
    "Collection Priority",
    "Reports",
    "Data Quality",
    "Settings",
]


def main() -> None:
    shell.ensure_table(
        "waste_reports",
        {
            "saved_at": "TEXT",
            "place": "TEXT",
            "zone": "TEXT",
            "category": "TEXT",
            "file_name": "TEXT",
            "notes": "TEXT",
            "data_origin": "TEXT",
        },
    )
    shell.launch(
        SPEC,
        [
            ("Waste Overview", overview),
            ("Waste Hotspot Map", hotspot_map),
            ("Waste Category Analysis", categories),
            ("Collection Monitoring", collection),
            ("Area Comparison", areas),
            ("Waste Trends", trends),
            ("Image-Based Reporting", images),
            ("Hotspot Prediction", prediction),
            ("Collection Priority", priority),
            ("Reports", reports),
            ("Data Quality", quality),
            ("Settings", settings),
        ],
    )


def facilities() -> pd.DataFrame:
    return shell.load_csv("data/processed/waste_facilities.csv")


def reports_frame() -> pd.DataFrame:
    return shell.read_table("waste_reports")


def overview(spec: dict) -> None:
    frame = facilities()
    if not shell.require(frame, "Waste-facility file not found."):
        return
    shell.kpis(
        [
            ("Mapped facilities", str(len(frame))),
            ("Areas", str(frame["zone"].nunique())),
            ("Student reports", str(len(reports_frame()))),
        ]
    )
    st.caption("OpenStreetMap amenities are bin and recycling points that were mapped. They are not a cleanliness score and not collection tonnage.")
    shell.map_points(spec, frame, popup_cols=["name", "amenity", "zone"], limit=200)
    counts = frame["amenity"].fillna("unspecified").value_counts()
    shell.bar_chart(spec, counts.index, counts.values, "Mapped amenity type")


def hotspot_map(spec: dict) -> None:
    st.subheader("Mapped facilities")
    st.caption("Clusters show where amenities were mapped, not where waste is piled.")
    shell.map_points(spec, shell.pick_zone(facilities()), popup_cols=["name", "amenity", "zone"], limit=300)
    reports = reports_frame()
    if reports.empty:
        st.info("Student photograph reports are listed under Image-Based Reporting. None are saved yet, so they are not drawn here.")
    else:
        st.markdown("**Student reports are a separate list. They do not have verified coordinates unless a zone centre is stored later.**")
        shell.show_table(reports, file_name="cleangurugram_reports.csv")


def categories(spec: dict) -> None:
    frame = facilities()
    if not shell.require(frame, "Waste-facility file not found."):
        return
    st.subheader("Categories in the map extract")
    counts = frame["amenity"].fillna("unspecified").value_counts()
    shell.bar_chart(spec, counts.index, counts.values, "Amenity values")
    reports = reports_frame()
    if not reports.empty:
        st.markdown("**Categories students assigned to their own photographs**")
        picked = reports["category"].value_counts()
        shell.bar_chart(spec, picked.index, picked.values, "Student-assigned categories")
    st.caption("A student-assigned category is not an automatic image class. No waste-image model is loaded.")


def collection(spec: dict) -> None:
    st.subheader("Collection")
    st.info("Municipal collection rounds and tonnage were not in the OpenStreetMap extract. This page does not invent a collection rate.")
    frame = facilities()
    if not frame.empty:
        st.markdown(f"The extract contains {len(frame)} mapped waste amenities. That count is not the number of trucks or the weight collected.")


def areas(spec: dict) -> None:
    frame = facilities()
    if not shell.require(frame, "Waste-facility file not found."):
        return
    counts = frame["zone"].value_counts()
    shell.bar_chart(spec, counts.index, counts.values, "Mapped waste amenities by sampling zone")
    st.caption("A zone with fewer mapped points may simply be less complete in OpenStreetMap.")


def trends(spec: dict) -> None:
    st.subheader("Trends")
    st.info("The facility extract is one snapshot, so it has no daily waste trend. Student reports can be counted by the day they were saved.")
    reports = reports_frame()
    if reports.empty:
        st.caption("No student report yet.")
        return
    reports["day"] = reports["saved_at"].astype(str).str.slice(0, 10)
    counts = reports["day"].value_counts().sort_index()
    shell.bar_chart(spec, counts.index, counts.values, "Student reports by day saved")


def images(spec: dict) -> None:
    st.subheader("Photograph report")
    st.warning("The photograph is stored as a report you label. The app does not decide paper, plastic, or wet waste from the pixels.")
    upload = st.file_uploader("Photograph", type=["jpg", "jpeg", "png", "webp"])
    features = None
    file_name = ""
    if upload is not None:
        image = vision.decode_bgr(upload.getvalue())
        ok, message = vision.validate_image(image)
        if not ok:
            st.error(message)
        else:
            import cv2

            st.image(cv2.cvtColor(image, cv2.COLOR_BGR2RGB), use_column_width=True)
            features = vision.appearance_features(image)
            st.json(features)
            file_name = upload.name
            st.caption("Colour and edge figures are not a waste class.")
    zones = shell.load_csv("data/processed/sampling_zones.csv")
    with st.form("report"):
        place = st.text_input("Place")
        zone = st.selectbox("Area", zones["zone"].astype(str).tolist() if not zones.empty else ["Gurugram"])
        category = st.selectbox("Category you assign", ["wet waste", "dry waste", "mixed", "bin overflow", "not sure"])
        notes = st.text_area("What you saw")
        if st.form_submit_button("Save report"):
            shell.insert_row(
                "waste_reports",
                {
                    "saved_at": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M"),
                    "place": place.strip(),
                    "zone": zone,
                    "category": category,
                    "file_name": file_name,
                    "notes": notes.strip(),
                    "data_origin": "student_observation",
                },
            )
            st.success("Saved as a student observation. It was not sent to MCG.")
    shell.show_table(reports_frame(), file_name="cleangurugram_student_reports.csv")


def prediction(spec: dict) -> None:
    st.subheader("Where reports accumulate")
    reports = reports_frame()
    if reports.empty or reports["zone"].nunique() < 1:
        st.info("Hotspot ranking from photographs starts after student reports are saved. Mapped amenities are not treated as predicted piles of waste.")
        return
    counts = reports["zone"].value_counts()
    shell.bar_chart(spec, counts.index, counts.values, "Student reports by area")
    st.caption("This count is only the reports saved in this app.")


def priority(spec: dict) -> None:
    reports = reports_frame()
    st.subheader("Follow-up order for saved reports")
    if reports.empty:
        st.info("No reports yet.")
        return
    weight = {"bin overflow": 3, "mixed": 2, "wet waste": 2, "dry waste": 1, "not sure": 1}
    ranked = reports.copy()
    ranked["priority"] = ranked["category"].map(weight).fillna(1)
    shell.show_table(ranked.sort_values("priority", ascending=False), file_name="cleangurugram_priority.csv")
    st.caption("Priority is a classroom ordering of the notes you saved, not a municipal work order.")


def reports(spec: dict) -> None:
    frame = facilities()
    notes = reports_frame()
    lines = [
        f"Mapped OpenStreetMap waste amenities: {len(frame)}",
        f"Student reports: {len(notes)}",
        "Amenities and student reports are different sources and are not added into one cleanliness index.",
    ]
    st.subheader("Report")
    for line in lines:
        st.markdown(f"- {line}")
    shell.pdf_download(spec, "Cleanliness sources", lines, "cleangurugram_report.pdf")


def quality(spec: dict) -> None:
    st.subheader("Data quality")
    shell.quality_block(facilities(), zone_col="zone")
    st.markdown("**Student reports**")
    notes = reports_frame()
    if notes.empty:
        st.caption("No student rows yet.")
    else:
        st.caption("Origin of every saved report: student_observation.")
        shell.show_table(notes, file_name="cleangurugram_quality.csv")


def settings(spec: dict) -> None:
    shell.settings_page(
        spec,
        [
            "Facilities: data/processed/waste_facilities.csv (OpenStreetMap).",
            "Photograph reports: database/local.db, labelled student_observation.",
            "No image classifier assigns a waste category.",
        ],
    )
