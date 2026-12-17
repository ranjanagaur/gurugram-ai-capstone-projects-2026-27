"""GreenMap AI. Green space comes from OpenStreetMap. NDVI is calculated only from uploaded bands."""

from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

from src import shell, vision
from src.spec import SPEC

MENUS = [
    "Green Dashboard",
    "Green Cover Map",
    "Park Explorer",
    "Satellite Analysis",
    "NDVI Analysis",
    "Vegetation Trends",
    "Area Comparison",
    "Urban Heat Analysis",
    "Environmental Insights",
    "Reports",
    "Data Sources",
    "Settings",
]


def main() -> None:
    shell.launch(
        SPEC,
        [
            ("Green Dashboard", dashboard),
            ("Green Cover Map", cover_map),
            ("Park Explorer", parks),
            ("Satellite Analysis", satellite),
            ("NDVI Analysis", ndvi),
            ("Vegetation Trends", trends),
            ("Area Comparison", areas),
            ("Urban Heat Analysis", heat),
            ("Environmental Insights", insights),
            ("Reports", reports),
            ("Data Sources", sources),
            ("Settings", settings),
        ],
    )


def green() -> pd.DataFrame:
    return shell.load_csv("data/processed/green_spaces.csv")


def dashboard(spec: dict) -> None:
    frame = green()
    if not shell.require(frame, "Green-space file not found."):
        return
    named = frame["name"].fillna("").astype(str).str.len().gt(0).sum() if "name" in frame.columns else 0
    area = pd.to_numeric(frame["area_m2"], errors="coerce") if "area_m2" in frame.columns else pd.Series(dtype=float)
    shell.kpis(
        [
            ("Mapped features", f"{len(frame):,}"),
            ("Named", str(int(named))),
            ("With an area", str(int(area.notna().sum()))),
            ("Areas", str(frame["zone"].nunique())),
        ]
    )
    st.caption("OpenStreetMap centres are not a green-cover percentage. One Sentinel-2 NDVI rectangle is on the Satellite page. It does not cover the whole district.")
    shell.map_points(spec, frame.sample(min(400, len(frame)), random_state=1) if len(frame) else frame, popup_cols=["name", "green_class", "zone"], limit=400)
    counts = frame["green_class"].fillna(frame.get("leisure", pd.Series(dtype=str))).astype(str).value_counts().head(8)
    shell.bar_chart(spec, counts.index, counts.values, "Mapped class")


def cover_map(spec: dict) -> None:
    frame = shell.pick_zone(green())
    st.subheader("Green-space centres")
    shell.map_points(spec, frame, popup_cols=["name", "green_class", "leisure", "zone", "area_m2"], limit=900)
    st.caption("A marker is a polygon centre, not the outline of the park.")


def parks(spec: dict) -> None:
    frame = green()
    if not shell.require(frame, "Green-space file not found."):
        return
    query = st.text_input("Search name")
    work = frame
    if query and "name" in work.columns:
        work = work[work["name"].astype(str).str.contains(query, case=False, na=False)]
    kind = st.selectbox("Class", ["All"] + sorted(work["green_class"].dropna().astype(str).unique().tolist()))
    if kind != "All":
        work = work[work["green_class"].astype(str) == kind]
    shell.show_table(work[["name", "green_class", "leisure", "zone", "area_m2", "latitude", "longitude"]], file_name="greenmap_places.csv")


def _ndvi_scene() -> dict:
    path = shell.ROOT / "data" / "processed" / "ndvi_scene.json"
    if not path.exists():
        return {}
    import json
    return json.loads(path.read_text(encoding="utf-8"))


def satellite(spec: dict) -> None:
    st.subheader("One Sentinel-2 scene")
    scene = _ndvi_scene()
    preview = shell.ROOT / "data" / "processed" / "ndvi_preview.png"
    if not scene or not preview.exists():
        st.info("No satellite scene is stored yet. NDVI can still be calculated from a red band and a near-infrared band that you upload.")
        return
    st.image(str(preview), use_column_width=True)
    st.caption(
        f"{scene['scene_id']} on {scene['datetime']}. "
        f"{scene['place']} Green in the preview is higher NDVI. The colour scale is a display of the real calculation, not a city-wide green-cover percentage."
    )
    shell.kpis(
        [
            ("Mean NDVI", f"{scene['mean_ndvi']:.3f}"),
            ("Median NDVI", f"{scene['median_ndvi']:.3f}"),
            ("Pixels", f"{int(scene['pixels']):,}"),
        ]
    )
    st.caption(scene["source"] + " Formula: " + scene["formula"] + ".")


def ndvi(spec: dict) -> None:
    st.subheader("NDVI")
    scene = _ndvi_scene()
    if scene:
        st.markdown(
            f"For the stored Sentinel-2 scene, mean NDVI in the rectangle is **{scene['mean_ndvi']:.3f}** "
            f"(median {scene['median_ndvi']:.3f}, range {scene['min_ndvi']:.3f} to {scene['max_ndvi']:.3f}). "
            "That figure is only for the rectangle named on the satellite page."
        )
    st.markdown("You can also calculate NDVI = (NIR − Red) / (NIR + Red) from two uploaded bands of the same size. A number appears only after both files are read.")
    red_file = st.file_uploader("Red band (grayscale image)", type=["png", "jpg", "jpeg", "tif", "tiff"], key="red")
    nir_file = st.file_uploader("Near-infrared band (grayscale image)", type=["png", "jpg", "jpeg", "tif", "tiff"], key="nir")
    if red_file is None or nir_file is None:
        st.caption("No city NDVI is displayed, because no scene was processed in this project.")
        return
    import cv2

    red = cv2.imdecode(np.frombuffer(red_file.getvalue(), dtype=np.uint8), cv2.IMREAD_GRAYSCALE)
    nir = cv2.imdecode(np.frombuffer(nir_file.getvalue(), dtype=np.uint8), cv2.IMREAD_GRAYSCALE)
    if red is None or nir is None:
        st.error("One of the files could not be read as an image.")
        return
    try:
        stats = vision.ndvi_stats(red, nir)
    except ValueError as exc:
        st.error(str(exc))
        return
    shell.kpis(
        [
            ("Mean NDVI", f"{stats['mean_ndvi']:.3f}"),
            ("Min", f"{stats['min_ndvi']:.3f}"),
            ("Max", f"{stats['max_ndvi']:.3f}"),
            ("Pixels", f"{stats['pixels']:,}"),
        ]
    )
    st.caption("These numbers describe the two files you uploaded. They are not an official Gurugram green-cover percentage.")


def trends(spec: dict) -> None:
    st.subheader("Vegetation over time")
    st.info("The OpenStreetMap extract is a single snapshot, so a vegetation time series is not plotted. A trend would need repeated satellite scenes, which were not downloaded.")


def areas(spec: dict) -> None:
    frame = green()
    if not shell.require(frame, "Green-space file not found."):
        return
    counts = frame["zone"].value_counts()
    shell.bar_chart(spec, counts.index, counts.values, "Mapped green features by sampling zone")
    if "area_m2" in frame.columns and pd.to_numeric(frame["area_m2"], errors="coerce").notna().any():
        totals = frame.assign(area_m2=pd.to_numeric(frame["area_m2"], errors="coerce")).groupby("zone")["area_m2"].sum().sort_values(ascending=False)
        shell.bar_chart(spec, totals.index, (totals / 10000).round(2), "Summed polygon area (hectares) where OpenStreetMap stored an area")
        st.caption("The hectare sum is of polygons whose centres fall near that sampling point. It is not the share of the sector that is green.")


def heat(spec: dict) -> None:
    st.subheader("Urban heat")
    st.info("No land-surface temperature grid was downloaded. This page does not show heat values for Gurugram.")


def insights(spec: dict) -> None:
    frame = green()
    if not shell.require(frame, "Green-space file not found."):
        return
    named = frame["name"].fillna("").astype(str).str.len().gt(0).mean() if "name" in frame.columns else 0
    st.markdown(f"- {named * 100:.0f}% of features in the file have a name.")
    scene = _ndvi_scene()
    if scene:
        st.markdown(
            f"- One Sentinel-2 NDVI scene is stored. Mean NDVI in that rectangle is {scene['mean_ndvi']:.3f}. It is not a district green-cover percentage."
        )
    st.markdown("- Land-surface temperature is still absent. No heat value is shown.")
    st.markdown("- Park markers are polygon centres from OpenStreetMap.")


def reports(spec: dict) -> None:
    frame = green()
    lines = [
        f"Mapped green features: {len(frame)}",
        "Source: OpenStreetMap, plus one Sentinel-2 scene for a central rectangle.",
        f"Mean NDVI in that rectangle: {_ndvi_scene().get('mean_ndvi', 'not stored')}. This is not a district percentage.",
        "Land-surface temperature was not loaded.",
    ]
    st.subheader("Report")
    for line in lines:
        st.markdown(f"- {line}")
    shell.pdf_download(spec, "Green cover inventory", lines, "greenmap_report.pdf")


def sources(spec: dict) -> None:
    shell.quality_block(green(), zone_col="zone")
    st.markdown("NDVI on the NDVI page is computed from uploaded red and near-infrared images only.")


def settings(spec: dict) -> None:
    shell.settings_page(
        spec,
        [
            "Green spaces: data/processed/green_spaces.csv",
            "Do not quote a green-cover percentage or an NDVI value that this app did not calculate from a scene.",
        ],
    )
