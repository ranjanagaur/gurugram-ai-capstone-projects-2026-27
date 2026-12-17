"""JalTrack. Groundwater is the downloaded series. Household use and supply hours are not invented."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src import shell
from src.spec import SPEC

MENUS = [
    "Water Dashboard",
    "Water Supply Monitor",
    "Supply Interruption Records",
    "Water Network Map",
    "Groundwater Insights",
    "Water Quality",
    "Consumption Trends",
    "Anomaly Detection",
    "Area Comparison",
    "Reports",
    "Model Performance",
    "Settings",
]


def main() -> None:
    shell.ensure_table(
        "interruptions",
        {"when_noted": "TEXT", "area": "TEXT", "hours": "TEXT", "note": "TEXT", "data_origin": "TEXT"},
    )
    shell.ensure_table(
        "quality_notes",
        {"when_noted": "TEXT", "place": "TEXT", "ph": "TEXT", "tds": "TEXT", "note": "TEXT", "data_origin": "TEXT"},
    )
    shell.launch(
        SPEC,
        [
            ("Water Dashboard", dashboard),
            ("Water Supply Monitor", supply),
            ("Supply Interruption Records", interruptions),
            ("Water Network Map", network),
            ("Groundwater Insights", insights),
            ("Water Quality", quality),
            ("Consumption Trends", consumption),
            ("Anomaly Detection", anomalies),
            ("Area Comparison", areas),
            ("Reports", reports),
            ("Model Performance", performance),
            ("Settings", settings),
        ],
    )


def wells() -> pd.DataFrame:
    frame = shell.load_csv("data/processed/gurugram_groundwater.csv")
    if "source_date" in frame.columns:
        frame["source_date"] = pd.to_datetime(frame["source_date"], errors="coerce")
    return frame


def dashboard(spec: dict) -> None:
    frame = wells()
    if not shell.require(frame, "Groundwater file not found."):
        return
    shell.kpis(
        [
            ("Well records", f"{len(frame):,}"),
            ("Wells", str(frame["well_id"].nunique())),
            ("Mean level (m)", f"{frame['water_level_m'].mean():.2f}"),
            ("Areas", str(frame["zone"].nunique()) if "zone" in frame.columns else "—"),
        ]
    )
    st.caption("Levels are CGWB groundwater records. They are not hours of municipal supply and not litres used in a house.")
    shell.map_points(spec, frame.groupby("well_id", as_index=False).tail(1) if "well_id" in frame.columns else frame, popup_cols=["well_id", "zone", "water_level_m"], value_col="water_level_m", limit=400)
    ranked = shell.rank_means(frame, "zone", "water_level_m")
    shell.bar_chart(spec, ranked["zone"], ranked["water_level_m"].round(2), "Mean reported groundwater level by sampling zone")


def supply(spec: dict) -> None:
    st.subheader("Municipal supply")
    st.info(
        "Supply hours, pressure, and household litres are not in the CGWB file. "
        "Nothing on this page is a Gurugram supply reading. Interruption notes can be typed in the next menu."
    )
    frame = wells()
    if not frame.empty and "source_date" in frame.columns:
        st.markdown("The dated series that does exist is groundwater level.")
        shell.line_chart(spec, frame.dropna(subset=["source_date"]), "source_date", "water_level_m", "Groundwater level over the dated records", "zone")


def interruptions(spec: dict) -> None:
    st.subheader("Interruption notes")
    st.caption("Save only an interruption you actually noted. The row stays on this computer and is not a GMDA complaint.")
    with st.form("cut"):
        area = st.text_input("Area")
        hours = st.text_input("What happened to supply")
        note = st.text_area("Detail")
        if st.form_submit_button("Save note") and area.strip():
            shell.insert_row(
                "interruptions",
                {
                    "when_noted": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M"),
                    "area": area.strip(),
                    "hours": hours.strip(),
                    "note": note.strip(),
                    "data_origin": "student_observation",
                },
            )
            st.success("Saved.")
    shell.show_table(shell.read_table("interruptions"), file_name="jaltrack_interruptions.csv")


def network(spec: dict) -> None:
    frame = wells()
    st.subheader("Well locations from the CGWB extract")
    st.caption("These are groundwater wells, not the municipal pipe network. A pipe map was not available.")
    shell.map_points(spec, frame, popup_cols=["well_id", "block", "zone", "water_level_m", "source_date"], value_col="water_level_m", limit=800)


def insights(spec: dict) -> None:
    frame = wells()
    if not shell.require(frame, "Groundwater file not found."):
        return
    st.subheader("Groundwater")
    if "year" in frame.columns:
        yearly = frame.groupby("year", as_index=False)["water_level_m"].mean()
        shell.line_chart(spec, yearly, "year", "water_level_m", "Mean level by year in this extract")
    st.caption("A change in level is not automatically a supply cut. The unit follows the CGWB column used when the file was built.")
    shell.show_model_card()


def quality(spec: dict) -> None:
    st.subheader("Water quality")
    st.info("No laboratory water-quality table was downloaded. pH and TDS appear only when you enter a measurement you have.")
    with st.form("lab"):
        place = st.text_input("Place")
        ph = st.text_input("pH, if you have a reading")
        tds = st.text_input("TDS, if you have a reading")
        note = st.text_input("Source of the reading")
        if st.form_submit_button("Save measurement") and place.strip() and (ph.strip() or tds.strip()):
            shell.insert_row(
                "quality_notes",
                {
                    "when_noted": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M"),
                    "place": place.strip(),
                    "ph": ph.strip(),
                    "tds": tds.strip(),
                    "note": note.strip(),
                    "data_origin": "student_entered_measurement",
                },
            )
            st.success("Saved as a measurement you entered. It is not a city-wide quality survey.")
    shell.show_table(shell.read_table("quality_notes"), file_name="jaltrack_quality.csv")


def consumption(spec: dict) -> None:
    st.subheader("Consumption")
    st.warning("Household and building water consumption was not available. No litre-per-home series is shown, because none was measured for this project.")
    frame = wells()
    if not frame.empty and "source_date" in frame.columns:
        st.markdown("The long record that can be charted is groundwater level, labelled as such.")
        shell.line_chart(spec, frame.dropna(subset=["source_date"]), "source_date", "water_level_m", "CGWB groundwater level, not consumption", "zone")


def anomalies(spec: dict) -> None:
    frame = wells()
    if not shell.require(frame, "Groundwater file not found."):
        return
    st.subheader("Unusual groundwater levels")
    st.caption("A row is flagged when its level is more than two standard deviations from that well's own mean. This is not a leak alarm and not a supply failure.")
    pieces = []
    for well_id, group in frame.groupby("well_id"):
        series = pd.to_numeric(group["water_level_m"], errors="coerce")
        if series.std(skipna=True) in (0, None) or series.notna().sum() < 4:
            continue
        z = (series - series.mean()) / series.std()
        flagged = group.loc[z.abs() > 2].copy()
        if not flagged.empty:
            flagged["z_score"] = z.loc[flagged.index].round(2)
            pieces.append(flagged)
    if not pieces:
        st.info("No well with enough history had a level beyond two standard deviations.")
        return
    found = pd.concat(pieces, ignore_index=True)
    shell.kpis([("Flagged records", str(len(found))), ("Wells", str(found["well_id"].nunique()))])
    shell.show_table(found[["well_id", "zone", "source_date", "water_level_m", "z_score"]], file_name="jaltrack_anomalies.csv")


def areas(spec: dict) -> None:
    frame = wells()
    if not shell.require(frame, "Groundwater file not found."):
        return
    ranked = shell.rank_means(frame, "zone", "water_level_m")
    ranked["water_level_m"] = ranked["water_level_m"].round(2)
    shell.bar_chart(spec, ranked["zone"], ranked["water_level_m"], "Mean groundwater level by zone")
    counts = frame.groupby("zone")["well_id"].nunique()
    shell.bar_chart(spec, counts.index, counts.values, "Distinct wells by zone")


def reports(spec: dict) -> None:
    frame = wells()
    lines = [
        f"Groundwater rows: {len(frame)}",
        "Source: CGWB levels for Gurugram in the processed extract.",
        "Municipal supply hours and household consumption are not in this app.",
        f"Interruption notes saved: {len(shell.read_table('interruptions'))}",
        f"Quality readings entered: {len(shell.read_table('quality_notes'))}",
    ]
    st.subheader("Report")
    for line in lines:
        st.markdown(f"- {line}")
    shell.pdf_download(spec, "Groundwater summary", lines, "jaltrack_report.pdf")


def performance(spec: dict) -> None:
    shell.quality_block(wells(), zone_col="zone")
    shell.show_model_card()


def settings(spec: dict) -> None:
    shell.settings_page(
        spec,
        [
            "Groundwater: data/processed/gurugram_groundwater.csv",
            "Interruption and quality notes are typed locally and stored in database/local.db.",
            "Do not describe a groundwater level as a supply hour or a household bill.",
        ],
    )
