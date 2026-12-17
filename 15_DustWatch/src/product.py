"""DustWatch. Construction points are land use. The photo index is visual haze, not PM2.5."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src import shell, vision
from src.spec import SPEC

MENUS = [
    "Dust Overview",
    "Road Dust Map",
    "Image-Based Dust Assessment",
    "Road Condition Analysis",
    "Observation Records",
    "Area Comparison",
    "Weather Relationship",
    "Dust Hotspots",
    "Trend Analysis",
    "Reports",
    "Model Performance",
    "Settings",
]


def main() -> None:
    shell.ensure_table(
        "dust_notes",
        {
            "saved_at": "TEXT",
            "place": "TEXT",
            "zone": "TEXT",
            "visual_dust_index": "REAL",
            "band": "TEXT",
            "weather_note": "TEXT",
            "road_note": "TEXT",
            "data_origin": "TEXT",
        },
    )
    shell.launch(
        SPEC,
        [
            ("Dust Overview", overview),
            ("Road Dust Map", dust_map),
            ("Image-Based Dust Assessment", assess),
            ("Road Condition Analysis", roads),
            ("Observation Records", records),
            ("Area Comparison", areas),
            ("Weather Relationship", weather),
            ("Dust Hotspots", hotspots),
            ("Trend Analysis", trends),
            ("Reports", reports),
            ("Model Performance", performance),
            ("Settings", settings),
        ],
    )


def sites() -> pd.DataFrame:
    return shell.load_csv("data/processed/construction_sites.csv")


def notes() -> pd.DataFrame:
    return shell.read_table("dust_notes")


def overview(spec: dict) -> None:
    frame = sites()
    shell.kpis(
        [
            ("Mapped construction features", str(len(frame))),
            ("Visual assessments saved", str(len(notes()))),
        ]
    )
    st.caption("Construction land use from OpenStreetMap is context. It is not a dust measurement and it is not PM2.5 or PM10.")
    if not frame.empty:
        shell.map_points(spec, frame, popup_cols=["name", "landuse", "zone"], limit=200)
        counts = frame["zone"].value_counts()
        shell.bar_chart(spec, counts.index, counts.values, "Construction features by sampling zone")


def dust_map(spec: dict) -> None:
    st.subheader("Construction features")
    st.caption("These pins are land-use points, not dust monitors.")
    shell.map_points(spec, shell.pick_zone(sites()), popup_cols=["name", "landuse", "zone"], limit=400)
    saved = notes()
    if not saved.empty:
        st.markdown("**Visual assessments you saved**")
        shell.show_table(saved, file_name="dustwatch_notes.csv")


def assess(spec: dict) -> None:
    st.subheader("Visual dust index")
    st.warning(vision.DUST_NOTE)
    upload = st.file_uploader("Road photograph", type=["jpg", "jpeg", "png", "webp"])
    result = None
    file_note = ""
    if upload is not None:
        image = vision.decode_bgr(upload.getvalue())
        ok, message = vision.validate_image(image)
        if not ok:
            st.error(message)
        else:
            import cv2

            result, marked = vision.annotate_dust(image)
            st.image(cv2.cvtColor(marked, cv2.COLOR_BGR2RGB), use_column_width=True)
            st.caption("Tinted pixels are bright and smooth. That is the visual haze mask. It is not PM2.5 or PM10.")
            shell.kpis(
                [
                    ("Visual index", str(result["visual_dust_index"])),
                    ("Band", result["band"]),
                    ("Contrast", str(result["contrast"])),
                ]
            )
            st.caption(result["note"])
            file_note = upload.name
    zones = shell.load_csv("data/processed/sampling_zones.csv")
    with st.form("dust"):
        place = st.text_input("Road or junction")
        zone = st.selectbox("Area", zones["zone"].astype(str).tolist() if not zones.empty else ["Gurugram"])
        weather_note = st.text_input("Weather you observed (wind, rain, dry)")
        road_note = st.text_input("Road surface you saw")
        if st.form_submit_button("Save observation"):
            shell.insert_row(
                "dust_notes",
                {
                    "saved_at": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M"),
                    "place": place.strip() or file_note,
                    "zone": zone,
                    "visual_dust_index": None if result is None else result["visual_dust_index"],
                    "band": "" if result is None else result["band"],
                    "weather_note": weather_note.strip(),
                    "road_note": road_note.strip(),
                    "data_origin": "student_visual_observation",
                },
            )
            st.success("Saved as a visual observation. It is not a PM reading.")


def roads(spec: dict) -> None:
    st.subheader("Road notes beside the visual index")
    frame = notes()
    if frame.empty:
        st.info("Save a photograph assessment with a road note to compare them. Construction land use is not a road-damage score.")
        return
    shell.show_table(frame[["saved_at", "place", "zone", "visual_dust_index", "road_note", "band"]], file_name="dustwatch_roads.csv")


def records(spec: dict) -> None:
    shell.show_table(notes(), file_name="dustwatch_records.csv")


def areas(spec: dict) -> None:
    st.markdown("**Construction features (land use, not dust)**")
    frame = sites()
    if not frame.empty:
        counts = frame["zone"].value_counts()
        shell.bar_chart(spec, counts.index, counts.values, "Mapped construction features")
    saved = notes()
    if saved.empty:
        st.caption("No visual index by area until observations are saved.")
        return
    means = shell.rank_means(saved, "zone", "visual_dust_index")
    if not means.empty:
        shell.bar_chart(spec, means["zone"], means["visual_dust_index"].round(1), "Mean visual index of saved photographs")


def weather(spec: dict) -> None:
    st.subheader("Weather notes typed with the observation")
    st.info("A weather archive was not joined to these photographs. The relationship below uses only the weather words you saved, not PM2.5.")
    frame = notes()
    if frame.empty or frame["weather_note"].fillna("").astype(str).str.len().sum() == 0:
        st.caption("No weather notes yet.")
        return
    shell.show_table(frame[["saved_at", "zone", "weather_note", "visual_dust_index"]], file_name="dustwatch_weather.csv")


def hotspots(spec: dict) -> None:
    saved = notes()
    if saved.empty or saved["visual_dust_index"].dropna().empty:
        st.info("Visual hotspots appear after photograph assessments are saved. Construction pins are not called hotspots.")
        return
    ranked = shell.rank_means(saved, "zone", "visual_dust_index")
    shell.bar_chart(spec, ranked["zone"], ranked["visual_dust_index"].round(1), "Mean visual dust index")
    st.caption(vision.DUST_NOTE)


def trends(spec: dict) -> None:
    saved = notes()
    if saved.empty:
        st.info("The construction extract has no date, so it is not a dust trend. Save assessments to build a visual history.")
        return
    saved["day"] = saved["saved_at"].astype(str).str.slice(0, 10)
    grouped = saved.groupby("day", as_index=False)["visual_dust_index"].mean()
    shell.line_chart(spec, grouped, "day", "visual_dust_index", "Mean visual index by the day it was saved")


def reports(spec: dict) -> None:
    lines = [
        f"Construction features in the OSM extract: {len(sites())}",
        f"Visual observations: {len(notes())}",
        vision.DUST_NOTE,
        "Construction counts are not dust measurements.",
    ]
    for line in lines:
        st.markdown(f"- {line}")
    shell.pdf_download(spec, "Dust observation summary", lines, "dustwatch_report.pdf")


def performance(spec: dict) -> None:
    st.info("The visual index is a formula on contrast, saturation, and brightness. It has no PM2.5 error score, because it does not predict PM.")
    st.caption(vision.DUST_NOTE)


def settings(spec: dict) -> None:
    shell.settings_page(
        spec,
        [
            "Construction context: data/processed/construction_sites.csv",
            "Visual observations: database/local.db",
            "Do not report the visual index as PM2.5 or PM10.",
        ],
    )
