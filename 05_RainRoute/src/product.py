"""RainRoute. Rainfall is measured in the weather file. Waterlogging is only what someone records."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src import shell
from src.spec import SPEC

MENUS = [
    "Flood Risk Dashboard",
    "Rainfall Monitor",
    "Waterlogging Map",
    "Drainage Network",
    "Rainfall Trends",
    "Risk Assessment",
    "Area Comparison",
    "Weather Alerts",
    "Risk Forecast",
    "Reports",
    "Model Performance",
    "Settings",
]


def main() -> None:
    shell.ensure_table(
        "waterlogging",
        {
            "observed_on": "TEXT",
            "place": "TEXT",
            "zone": "TEXT",
            "latitude": "REAL",
            "longitude": "REAL",
            "status": "TEXT",
            "notes": "TEXT",
            "data_origin": "TEXT",
        },
    )
    shell.launch(
        SPEC,
        [
            ("Flood Risk Dashboard", dashboard),
            ("Rainfall Monitor", monitor),
            ("Waterlogging Map", water_map),
            ("Drainage Network", drainage),
            ("Rainfall Trends", trends),
            ("Risk Assessment", risk),
            ("Area Comparison", areas),
            ("Weather Alerts", alerts),
            ("Risk Forecast", forecast),
            ("Reports", reports),
            ("Model Performance", performance),
            ("Settings", settings),
        ],
    )


def rain() -> pd.DataFrame:
    return shell.load_csv("data/processed/daily_rainfall.csv")


def observations() -> pd.DataFrame:
    return shell.read_table("waterlogging")


def _latest(frame: pd.DataFrame) -> pd.DataFrame:
    return frame.sort_values("date").groupby("zone", as_index=False).tail(1)


def dashboard(spec: dict) -> None:
    frame = rain()
    if not shell.require(frame, "Rainfall file not found."):
        return
    latest = _latest(frame)
    day = latest["date"].max()
    shell.kpis(
        [
            ("Latest day", str(day.date())),
            ("Mean rain that day (mm)", f"{latest['precipitation_sum'].mean():.1f}"),
            ("Zones", str(frame["zone"].nunique())),
            ("Verified waterlogging notes", str((observations()["status"] == "Verified on the ground").sum() if not observations().empty else 0)),
        ]
    )
    st.caption("Rainfall is from the Open-Meteo archive. A rainy day is not a verified waterlogging incident.")
    shell.map_points(spec, latest, popup_cols=["zone", "date", "precipitation_sum", "imd_category"], value_col="precipitation_sum")
    window = frame[frame["date"] >= frame["date"].max() - pd.Timedelta(days=30)]
    shell.line_chart(spec, window, "date", "precipitation_sum", "Daily precipitation, last 30 days in the file", "zone")


def monitor(spec: dict) -> None:
    frame = shell.pick_dates(shell.pick_zone(rain()))
    if not shell.require(frame, "Rainfall file not found."):
        return
    st.subheader("Rainfall records")
    shell.kpis(
        [
            ("Days", f"{frame['date'].nunique()}"),
            ("Total mm in filter", f"{frame['precipitation_sum'].sum():.1f}"),
            ("Heaviest day", f"{frame['precipitation_sum'].max():.1f} mm"),
        ]
    )
    shell.show_table(
        frame.sort_values("date", ascending=False)[
            ["date", "zone", "precipitation_sum", "imd_category", "temperature_2m_mean", "wind_speed_10m_max"]
        ],
        file_name="rainroute_rainfall.csv",
    )


def water_map(spec: dict) -> None:
    st.subheader("Two different layers")
    st.markdown("**Predicted rainfall screen** uses the latest stored rain at each sampling centre. It is not a flooded street.")
    latest = _latest(rain())
    shell.map_points(spec, latest, popup_cols=["zone", "date", "precipitation_sum", "imd_category"], value_col="precipitation_sum")
    st.markdown("**Recorded waterlogging** appears only after someone saves a note. Verified and unverified notes are separate.")
    notes = observations()
    if notes.empty:
        st.info("No waterlogging note has been saved. Use Risk Assessment to add one.")
        return
    verified = notes[notes["status"] == "Verified on the ground"]
    reported = notes[notes["status"] != "Verified on the ground"]
    st.markdown(f"Verified notes: {len(verified)}. Other notes: {len(reported)}.")
    shell.map_points(spec, notes.dropna(subset=["latitude", "longitude"]), popup_cols=["place", "status", "zone", "observed_on", "notes"])


def drainage(spec: dict) -> None:
    st.subheader("Drainage network")
    st.info(
        "No drainage-line or elevation file was downloaded, so this page does not draw drains or mark low-lying land. "
        "Rainfall and saved waterlogging notes are the only geographic layers."
    )


def trends(spec: dict) -> None:
    frame = shell.pick_zone(rain())
    if not shell.require(frame, "Rainfall file not found."):
        return
    monthly = frame.copy()
    monthly["month"] = monthly["date"].dt.to_period("M").astype(str)
    grouped = monthly.groupby("month", as_index=False)["precipitation_sum"].sum()
    shell.bar_chart(spec, grouped["month"], grouped["precipitation_sum"].round(1), "Monthly precipitation summed across the zones in this filter")
    shell.line_chart(spec, frame, "date", "precipitation_sum", "Daily precipitation", "zone")


def risk(spec: dict) -> None:
    frame = rain()
    if not shell.require(frame, "Rainfall file not found."):
        return
    st.subheader("Rainfall rank is not a flood map")
    end = frame["date"].max()
    window = frame[frame["date"] >= end - pd.Timedelta(days=7)]
    ranked = window.groupby("zone", as_index=False)["precipitation_sum"].sum().sort_values("precipitation_sum", ascending=False)
    ranked["precipitation_sum"] = ranked["precipitation_sum"].round(1)
    shell.bar_chart(spec, ranked["zone"], ranked["precipitation_sum"], "Millimetres summed over the last 7 days in the file")
    st.caption("This rank is a rainfall total. It becomes a waterlogging record only when a person verifies standing water.")
    st.markdown("**Add a waterlogging note**")
    zones = sorted(frame["zone"].unique())
    with st.form("log"):
        observed = st.date_input("Date observed")
        place = st.text_input("Place")
        zone = st.selectbox("Sampling zone", zones)
        status = st.selectbox("Status", ["Reported, not verified", "Verified on the ground"])
        notes = st.text_area("What you saw")
        if st.form_submit_button("Save note"):
            centre = frame[frame["zone"] == zone].iloc[0]
            shell.insert_row(
                "waterlogging",
                {
                    "observed_on": str(observed),
                    "place": place.strip(),
                    "zone": zone,
                    "latitude": float(centre["latitude"]),
                    "longitude": float(centre["longitude"]),
                    "status": status,
                    "notes": notes.strip(),
                    "data_origin": "student_observation",
                },
            )
            st.success("Saved locally. The point is the sampling centre, and the note was not sent to a civic body.")
    shell.show_table(observations(), file_name="rainroute_waterlogging.csv")


def areas(spec: dict) -> None:
    frame = rain()
    if not shell.require(frame, "Rainfall file not found."):
        return
    ranked = shell.rank_means(frame, "zone", "precipitation_sum")
    ranked["precipitation_sum"] = ranked["precipitation_sum"].round(2)
    shell.bar_chart(spec, ranked["zone"], ranked["precipitation_sum"], "Mean daily precipitation by zone")
    st.caption("Nearby zones can share similar weather-model values.")


def alerts(spec: dict) -> None:
    frame = rain()
    if not shell.require(frame, "Rainfall file not found."):
        return
    st.subheader("Heavy-rain days stored in the archive")
    st.caption("These are IMD-style bands applied to the downloaded daily totals. They are not a live weather warning.")
    heavy = frame[frame["imd_category"].isin(["Heavy", "Very heavy", "Extremely heavy"])]
    shell.kpis([("Heavy zone-days", str(len(heavy))), ("Latest archive day", str(frame["date"].max().date()))])
    shell.show_table(
        heavy.sort_values("date", ascending=False)[["date", "zone", "precipitation_sum", "imd_category"]],
        file_name="rainroute_heavy_days.csv",
    )


def forecast(spec: dict) -> None:
    frame = rain()
    metrics = shell.read_metrics()
    if not shell.require(frame, "Rainfall file not found."):
        return
    st.subheader("Next-day rainfall")
    st.info(metrics.get("interpretation", "Compare the model with the persistence baseline before quoting it."))
    zone = st.selectbox("Zone", sorted(frame["zone"].unique()))
    history = frame[frame["zone"] == zone].sort_values("date")
    last = history.iloc[-1]
    row = {"zone": zone, "month": int(last["date"].month)}
    features = metrics.get("features") or []
    for feature in features:
        if feature in ("zone", "month"):
            continue
        if feature in history.columns:
            row[feature] = float(last[feature])
    row["month"] = int(last["date"].month)
    try:
        predicted = shell.score_model("models/next_day_rain.joblib", row)
        shell.kpis(
            [
                ("Model next-day mm", f"{predicted:.2f}"),
                ("Persistence (today's mm)", f"{float(last['precipitation_sum']):.2f}"),
                ("Test MAE of persistence", f"{metrics.get('persistence_test_mae', float('nan')):.2f}"),
            ]
        )
    except Exception as exc:
        st.error(f"The saved rainfall model could not score this row. {exc}")
    st.warning(metrics.get("limitation", ""))


def reports(spec: dict) -> None:
    frame = rain()
    notes = observations()
    lines = [
        f"Rainfall rows: {len(frame)}",
        "Source: Open-Meteo historical weather. Not a waterlogging register.",
        f"Saved waterlogging notes: {len(notes)}",
        f"Of which verified on the ground: {int((notes['status'] == 'Verified on the ground').sum()) if not notes.empty else 0}",
    ]
    if not frame.empty:
        lines.append(f"Archive: {frame['date'].min().date()} to {frame['date'].max().date()}")
    st.subheader("Report")
    for line in lines:
        st.markdown(f"- {line}")
    shell.pdf_download(spec, "Rainfall summary", lines, "rainroute_report.pdf")


def performance(spec: dict) -> None:
    shell.quality_block(rain(), "date", "zone")
    shell.show_model_card()


def settings(spec: dict) -> None:
    shell.settings_page(
        spec,
        [
            "Rainfall: data/processed/daily_rainfall.csv",
            "Waterlogging notes: database/local.db table waterlogging",
            "The rainfall model does not beat a persistence baseline on the held-out days.",
            "No drainage network was available to draw.",
        ],
    )
