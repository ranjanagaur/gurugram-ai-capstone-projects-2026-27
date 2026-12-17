"""ParkPulse. Parks are OpenStreetMap polygons. Visitor counts are not estimated."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src import shell
from src.spec import SPEC

MENUS = [
    "Parks Dashboard",
    "Park Explorer",
    "Interactive Park Map",
    "Facilities and Amenities",
    "Accessibility Analysis",
    "Usage Observations",
    "Green Space Distribution",
    "Area Comparison",
    "Park Recommendations",
    "Reports",
    "Data Quality",
    "Settings",
]


def main() -> None:
    shell.ensure_table(
        "park_visits",
        {"saved_at": "TEXT", "park": "TEXT", "zone": "TEXT", "note": "TEXT", "accessible": "TEXT", "data_origin": "TEXT"},
    )
    shell.launch(
        SPEC,
        [
            ("Parks Dashboard", dashboard),
            ("Park Explorer", explorer),
            ("Interactive Park Map", park_map),
            ("Facilities and Amenities", facilities),
            ("Accessibility Analysis", access),
            ("Usage Observations", usage),
            ("Green Space Distribution", distribution),
            ("Area Comparison", areas),
            ("Park Recommendations", recommendations),
            ("Reports", reports),
            ("Data Quality", quality),
            ("Settings", settings),
        ],
    )


def parks() -> pd.DataFrame:
    return shell.load_csv("data/processed/parks.csv")


def named(frame: pd.DataFrame) -> pd.DataFrame:
    if frame.empty or "name" not in frame.columns:
        return frame
    return frame[frame["name"].fillna("").astype(str).str.strip().str.len() > 0]


def dashboard(spec: dict) -> None:
    frame = parks()
    if not shell.require(frame, "Park file not found."):
        return
    titled = named(frame)
    area = pd.to_numeric(frame["area_m2"], errors="coerce") if "area_m2" in frame.columns else pd.Series(dtype=float)
    shell.kpis(
        [
            ("Park and garden records", f"{len(frame):,}"),
            ("Named", str(len(titled))),
            ("With an area", str(int(area.notna().sum()))),
            ("Visit notes", str(len(shell.read_table("park_visits")))),
        ]
    )
    st.caption("OpenStreetMap does not contain visitor counts, and this app does not invent them.")
    query = st.text_input("Find a park", placeholder="Park name")
    shown = named(frame) if query == "" else frame[frame["name"].astype(str).str.contains(query, case=False, na=False)]
    shell.map_points(spec, shown.head(250), popup_cols=["name", "leisure", "zone", "area_m2"], limit=250)
    counts = frame["zone"].value_counts().head(12)
    shell.bar_chart(spec, counts.index, counts.values, "Records by sampling zone")


def explorer(spec: dict) -> None:
    frame = parks()
    query = st.text_input("Park name")
    zone = st.selectbox("Area", ["All areas"] + sorted(frame["zone"].dropna().astype(str).unique()))
    work = frame
    if query:
        work = work[work["name"].astype(str).str.contains(query, case=False, na=False)]
    if zone != "All areas":
        work = work[work["zone"].astype(str) == zone]
    columns = [column for column in ["name", "leisure", "green_class", "zone", "area_m2", "latitude", "longitude"] if column in work.columns]
    shell.show_table(work[columns], file_name="parkpulse_parks.csv")


def park_map(spec: dict) -> None:
    frame = shell.pick_zone(parks())
    only_named = st.checkbox("Named parks only", value=True)
    if only_named:
        frame = named(frame)
    shell.map_points(spec, frame, popup_cols=["name", "leisure", "zone", "area_m2"], limit=700)
    st.caption("Each marker is a polygon centre. It is not a gate and not a visitor count.")


def facilities(spec: dict) -> None:
    frame = parks()
    st.subheader("Tags stored with the polygon")
    st.caption("Amenity and leisure tags are whatever OpenStreetMap recorded. A blank tag means the tag was empty, not that the park lacks the facility.")
    for column in ("leisure", "amenity", "green_class"):
        if column in frame.columns:
            counts = frame[column].fillna("(not tagged)").astype(str).value_counts().head(10)
            shell.bar_chart(spec, counts.index, counts.values, column)


def access(spec: dict) -> None:
    st.subheader("Accessibility")
    st.info("The park extract has no wheelchair or step-free tag, so accessibility is not claimed from the map. Save a note if you checked a park yourself.")
    frame = named(parks())
    choice = st.selectbox("Park", frame["name"].astype(str).head(200).tolist() if not frame.empty else ["Unknown"])
    status = st.selectbox("What you found", ["Not checked", "Step-free path seen", "Steps or a barrier seen", "Could not tell"])
    note = st.text_input("Note")
    if st.button("Save accessibility note") and choice:
        zone = ""
        match = frame[frame["name"].astype(str) == choice]
        if not match.empty:
            zone = str(match.iloc[0]["zone"])
        shell.insert_row(
            "park_visits",
            {
                "saved_at": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M"),
                "park": choice,
                "zone": zone,
                "note": note.strip(),
                "accessible": status,
                "data_origin": "student_observation",
            },
        )
        st.success("Saved locally.")
    shell.show_table(shell.read_table("park_visits"), file_name="parkpulse_access.csv")


def usage(spec: dict) -> None:
    st.subheader("Usage observations")
    st.warning("Do not type a visitor count unless you counted people. This form stores a note, not an official footfall figure.")
    frame = named(parks())
    park = st.selectbox("Park", frame["name"].astype(str).head(200).tolist() if not frame.empty else ["Unknown"], key="use")
    note = st.text_area("What you observed")
    if st.button("Save observation") and note.strip():
        zone = ""
        match = frame[frame["name"].astype(str) == park]
        if not match.empty:
            zone = str(match.iloc[0]["zone"])
        shell.insert_row(
            "park_visits",
            {
                "saved_at": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M"),
                "park": park,
                "zone": zone,
                "note": note.strip(),
                "accessible": "",
                "data_origin": "student_observation",
            },
        )
        st.success("Saved. It is not a visitor census.")
    notes = shell.read_table("park_visits")
    shell.show_table(notes, file_name="parkpulse_usage.csv")


def distribution(spec: dict) -> None:
    frame = parks()
    counts = frame["zone"].value_counts()
    shell.bar_chart(spec, counts.index, counts.values, "Mapped park and garden records by zone")
    if "area_m2" in frame.columns and pd.to_numeric(frame["area_m2"], errors="coerce").notna().any():
        totals = frame.assign(area_m2=pd.to_numeric(frame["area_m2"], errors="coerce")).groupby("zone")["area_m2"].sum().sort_values(ascending=False)
        shell.bar_chart(spec, totals.index, (totals / 10000).round(2), "Summed mapped area (hectares)")
        st.caption("Hectares are the sum of polygons with an area, assigned to the nearest sampling centre. They are not the percent of the sector that is park.")


def areas(spec: dict) -> None:
    frame = parks()
    summary = frame.groupby("zone").agg(records=("zone", "size"), named=("name", lambda series: series.fillna("").astype(str).str.len().gt(0).sum())).reset_index()
    shell.show_table(summary.sort_values("records", ascending=False), file_name="parkpulse_areas.csv")
    shell.bar_chart(spec, summary["zone"], summary["records"], "Records")


def recommendations(spec: dict) -> None:
    frame = named(parks())
    if frame.empty:
        st.info("No named parks in the file.")
        return
    st.caption("A suggestion uses the mapped area and whether a name exists. It does not use visitor numbers.")
    zone = st.selectbox("Prefer an area", ["Any"] + sorted(frame["zone"].dropna().astype(str).unique()))
    work = frame if zone == "Any" else frame[frame["zone"].astype(str) == zone]
    work = work.copy()
    work["area_m2"] = pd.to_numeric(work["area_m2"], errors="coerce")
    work = work.sort_values("area_m2", ascending=False)
    shell.show_table(work[["name", "zone", "leisure", "area_m2", "latitude", "longitude"]].head(12), file_name="parkpulse_suggestions.csv")
    shell.map_points(spec, work.head(12), popup_cols=["name", "zone", "area_m2"])


def reports(spec: dict) -> None:
    frame = parks()
    lines = [
        f"Park and garden records: {len(frame)}",
        f"Named: {len(named(frame))}",
        "Source: OpenStreetMap. Visitor counts are not included and were not estimated.",
        f"Observation notes: {len(shell.read_table('park_visits'))}",
    ]
    for line in lines:
        st.markdown(f"- {line}")
    shell.pdf_download(spec, "Park inventory", lines, "parkpulse_report.pdf")


def quality(spec: dict) -> None:
    frame = parks()
    shell.quality_block(frame, zone_col="zone")
    if "name" in frame.columns:
        missing = frame["name"].fillna("").astype(str).str.strip().eq("").mean()
        st.caption(f"{missing * 100:.0f}% of records have no name. They are still mapped polygons.")
    st.markdown("Observation notes use data_origin = student_observation and are not mixed into the OpenStreetMap counts.")


def settings(spec: dict) -> None:
    shell.settings_page(
        spec,
        [
            "Parks: data/processed/parks.csv",
            "Visit and accessibility notes: database/local.db",
            "Do not add visitor counts that were not observed.",
        ],
    )
