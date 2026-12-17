"""AquaClass. Building water use is a labelled synthetic series, not a school meter."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src import samples, shell
from src.spec import SPEC

MENUS = [
    "Water Dashboard",
    "Building Explorer",
    "Consumption Monitoring",
    "Floor-wise Analysis",
    "Water Usage Map",
    "Leakage Alerts",
    "Consumption Trends",
    "Anomaly Detection",
    "Conservation Recommendations",
    "Reports",
    "Model Performance",
    "Settings",
]


def main() -> None:
    shell.launch(
        SPEC,
        [
            ("Water Dashboard", dashboard),
            ("Building Explorer", buildings),
            ("Consumption Monitoring", monitor),
            ("Floor-wise Analysis", floors),
            ("Water Usage Map", usage_map),
            ("Leakage Alerts", alerts),
            ("Consumption Trends", trends),
            ("Anomaly Detection", anomalies),
            ("Conservation Recommendations", tips),
            ("Reports", reports),
            ("Model Performance", performance),
            ("Settings", settings),
        ],
    )


def water() -> pd.DataFrame:
    frame = samples.aqua_demonstration()
    frame["date"] = pd.to_datetime(frame["date"])
    return frame


def _flag(frame: pd.DataFrame) -> pd.DataFrame:
    pieces = []
    for keys, group in frame.groupby(["building", "floor"]):
        series = group["liters"]
        spread = float(series.std())
        if len(group) < 8 or spread == 0:
            continue
        scored = group.copy()
        scored["z_score"] = (series - series.mean()) / spread
        pieces.append(scored)
    if not pieces:
        return pd.DataFrame()
    return pd.concat(pieces, ignore_index=True)


def dashboard(spec: dict) -> None:
    st.warning(samples.AQUA_LABEL)
    frame = water()
    shell.kpis(
        [
            ("Buildings", str(frame["building"].nunique())),
            ("Mean litres", f"{frame['liters'].mean():.0f}"),
            ("Rows", f"{len(frame):,}"),
        ]
    )
    latest = frame.sort_values("date").groupby(["building", "floor"], as_index=False).tail(1)
    shell.bar_chart(spec, latest["building"] + " floor " + latest["floor"].astype(str), latest["liters"], "Latest synthetic day")


def buildings(spec: dict) -> None:
    st.warning(samples.AQUA_LABEL)
    frame = water()
    building = st.selectbox("Building", sorted(frame["building"].unique()))
    one = frame[frame["building"] == building]
    shell.line_chart(spec, one.groupby("date", as_index=False)["liters"].sum(), "date", "liters", building)
    shell.show_table(one.sort_values("date", ascending=False).head(80), file_name="aquaclass_building.csv")


def monitor(spec: dict) -> None:
    st.warning(samples.AQUA_LABEL)
    frame = water()
    daily = frame.groupby("date", as_index=False)["liters"].sum()
    shell.line_chart(spec, daily, "date", "liters", "Synthetic litres, all floors")
    shell.show_table(frame.sort_values(["date", "building", "floor"], ascending=False).head(100), file_name="aquaclass_monitor.csv")


def floors(spec: dict) -> None:
    st.warning(samples.AQUA_LABEL)
    frame = water()
    building = st.selectbox("Building", sorted(frame["building"].unique()), key="floor_building")
    means = frame[frame["building"] == building].groupby("floor", as_index=False)["liters"].mean()
    shell.bar_chart(spec, means["floor"].astype(str), means["liters"].round(1), "Mean litres by floor")


def usage_map(spec: dict) -> None:
    st.warning(samples.AQUA_LABEL)
    st.info(
        "The synthetic meters are not tied to Gurugram coordinates. "
        "A city map would pretend the school blocks have been surveyed, so this page lists buildings instead of dropping pins."
    )
    means = water().groupby("building", as_index=False)["liters"].mean()
    shell.show_table(means.round(1), file_name="aquaclass_buildings.csv")


def alerts(spec: dict) -> None:
    st.warning(samples.AQUA_LABEL + " A high z-score is an unusual synthetic reading, not a confirmed leak in a school pipe.")
    scored = _flag(water())
    alerts_frame = scored[scored["z_score"] > 2.5] if not scored.empty else scored
    if alerts_frame.empty:
        st.info("No synthetic row is above 2.5 standard deviations.")
        return
    shell.show_table(
        alerts_frame.sort_values("z_score", ascending=False)[["date", "building", "floor", "liters", "z_score"]],
        file_name="aquaclass_alerts.csv",
    )


def trends(spec: dict) -> None:
    st.warning(samples.AQUA_LABEL)
    frame = water()
    daily = frame.groupby(["date", "building"], as_index=False)["liters"].sum()
    shell.line_chart(spec, daily, "date", "liters", "Synthetic litres by building", "building")


def anomalies(spec: dict) -> None:
    st.warning("Anomaly means a z-score beyond 2 on that floor's own synthetic history.")
    scored = _flag(water())
    found = scored[scored["z_score"].abs() > 2] if not scored.empty else scored
    shell.kpis([("Flagged rows", str(len(found)))])
    if found.empty:
        st.info("None.")
        return
    shell.show_table(found[["date", "building", "floor", "liters", "z_score"]], file_name="aquaclass_anomalies.csv")


def tips(spec: dict) -> None:
    st.warning(samples.AQUA_LABEL)
    means = water().groupby(["building", "floor"], as_index=False)["liters"].mean().sort_values("liters", ascending=False)
    top = means.iloc[0]
    st.markdown(
        f"In the synthetic file, the highest mean is {top['building']} floor {int(top['floor'])} "
        f"({top['liters']:.0f} litres). Check that series first if you are demonstrating the alert. "
        "It is not evidence of a leak at school."
    )
    shell.show_table(means.round(1), file_name="aquaclass_means.csv")


def reports(spec: dict) -> None:
    frame = water()
    lines = [
        samples.AQUA_LABEL,
        f"Rows: {len(frame)}",
        f"Mean litres: {frame['liters'].mean():.1f}",
        "Alerts are z-scores on this synthetic series.",
    ]
    st.subheader("Report")
    for line in lines:
        st.markdown(f"- {line}")
    shell.pdf_download(spec, "Synthetic water summary", lines, "aquaclass_report.pdf")


def performance(spec: dict) -> None:
    st.info("No pretrained meter model is saved. Leak flags are a z-score rule on the synthetic series, and the alert page shows the rows that cross it.")
    scored = _flag(water())
    if not scored.empty:
        st.caption(f"Rows scored: {len(scored)}. Rows with z above 2.5: {int((scored['z_score'] > 2.5).sum())}.")


def settings(spec: dict) -> None:
    shell.settings_page(
        spec,
        [
            "Synthetic series: data/sample/synthetic_water.csv",
            "Do not describe the litres as a school meter.",
            "Gurugram groundwater is a different project and is not reused here.",
        ],
    )
