"""AirScope pages. Downloaded CAMS files and the saved forecast are left unchanged."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src import shell
from src.spec import SPEC

MENUS = [
    "Overview",
    "Live AQI",
    "Air Quality Map",
    "Monitoring Stations",
    "Pollutant Analysis",
    "Historical Trends",
    "Weather Correlation",
    "AQI Forecasting",
    "Hotspot Analysis",
    "Reports",
    "Data and Model Performance",
    "Settings",
]
POLLUTANTS = [
    ("pm2_5", "PM2.5 (µg/m³)"),
    ("pm10", "PM10 (µg/m³)"),
    ("no2", "NO2 (µg/m³)"),
    ("so2", "SO2 (µg/m³)"),
    ("co_mg", "CO (mg/m³)"),
    ("o3", "Ozone (µg/m³)"),
]


def main() -> None:
    shell.launch(SPEC, [(name, globals()[key]) for name, key in _handlers()])


def _handlers():
    return [
        ("Overview", "overview"),
        ("Live AQI", "live_aqi"),
        ("Air Quality Map", "air_map"),
        ("Monitoring Stations", "stations"),
        ("Pollutant Analysis", "pollutants"),
        ("Historical Trends", "trends"),
        ("Weather Correlation", "weather"),
        ("AQI Forecasting", "forecast"),
        ("Hotspot Analysis", "hotspots"),
        ("Reports", "reports"),
        ("Data and Model Performance", "performance"),
        ("Settings", "settings"),
    ]


def _frame() -> pd.DataFrame:
    return shell.load_csv(SPEC["primary_file"])


def _latest(frame: pd.DataFrame) -> pd.DataFrame:
    if frame.empty or "date" not in frame.columns:
        return frame
    return frame.sort_values("date").groupby("zone", as_index=False).tail(1)


def overview(spec: dict) -> None:
    frame = _frame()
    if not shell.require(frame, spec["empty_message"]):
        return
    latest = _latest(frame)
    day = latest["date"].max()
    worst = latest.loc[latest["indicative_aqi"].idxmax()]
    shell.kpis(
        [
            ("Latest day in file", str(day.date())),
            ("Mean indicative AQI", f"{latest['indicative_aqi'].mean():.0f}"),
            ("Mean PM2.5", f"{latest['pm2_5'].mean():.1f}"),
            ("Highest zone", str(worst["zone"])),
        ]
    )
    st.caption("Latest day means the last date stored from Open-Meteo CAMS. It is not a live CPCB monitor.")
    shell.map_points(spec, latest, popup_cols=["zone", "date", "pm2_5", "indicative_aqi", "aqi_category"], value_col="pm2_5")
    recent = frame[frame["date"] >= frame["date"].max() - pd.Timedelta(days=45)]
    shell.line_chart(spec, recent, "date", "pm2_5", "PM2.5 over the last 45 days in the file", "zone")
    ranked = shell.rank_means(latest, "zone", "indicative_aqi")
    shell.bar_chart(spec, ranked["zone"], ranked["indicative_aqi"].round(0), "Indicative AQI on the latest day, by sampling zone")


def live_aqi(spec: dict) -> None:
    frame = _frame()
    if not shell.require(frame, spec["empty_message"]):
        return
    latest = _latest(frame).sort_values("indicative_aqi", ascending=False)
    st.subheader("Latest stored day for each sampling zone")
    show = latest[
        ["zone", "date", "indicative_aqi", "aqi_category", "dominant_pollutant", "pm2_5", "pm10", "no2", "so2", "co_mg", "o3"]
    ].copy()
    show["indicative_aqi"] = show["indicative_aqi"].round(0)
    shell.show_table(show, file_name="airscope_latest_aqi.csv")
    st.caption(spec.get("quality_note", ""))


def air_map(spec: dict) -> None:
    frame = _frame()
    if not shell.require(frame, spec["empty_message"]):
        return
    latest = _latest(shell.pick_zone(frame))
    st.subheader("Sampling zones coloured by the latest PM2.5")
    shell.map_points(
        spec,
        latest,
        popup_cols=["zone", "date", "pm2_5", "pm10", "indicative_aqi", "aqi_category"],
        value_col="pm2_5",
    )
    st.caption("A marker is the sampling centre used for the CAMS request. It is not a CPCB station, and it does not cover the whole sector.")


def stations(spec: dict) -> None:
    zones = shell.load_csv("data/processed/sampling_zones.csv")
    frame = _frame()
    st.subheader("Sampling centres")
    st.markdown(
        "These coordinates were geocoded as places to request the atmospheric model. "
        "They are not the official monitoring-station list."
    )
    if not frame.empty:
        latest = _latest(frame)[["zone", "indicative_aqi", "aqi_category", "pm2_5", "date"]]
        zones = zones.merge(latest, on="zone", how="left")
    shell.show_table(zones, file_name="airscope_stations.csv")


def pollutants(spec: dict) -> None:
    frame = shell.pick_dates(shell.pick_zone(_frame()))
    if not shell.require(frame, spec["empty_message"]):
        return
    label = st.selectbox("Pollutant", [name for _, name in POLLUTANTS])
    column = dict((name, key) for key, name in POLLUTANTS)[label]
    st.subheader(label)
    shell.kpis([(label + " mean", f"{pd.to_numeric(frame[column], errors='coerce').mean():.2f}")])
    ranked = shell.rank_means(frame, "zone", column)
    shell.bar_chart(spec, ranked["zone"], ranked[column].round(2), f"Mean {label} by sampling zone")
    shell.line_chart(spec, frame, "date", column, f"{label} over the selected dates", "zone")


def trends(spec: dict) -> None:
    frame = shell.pick_dates(shell.pick_zone(_frame()))
    if not shell.require(frame, spec["empty_message"]):
        return
    st.subheader("Historical trends")
    for column, label in POLLUTANTS[:4]:
        shell.line_chart(spec, frame, "date", column, label, "zone")


def weather(spec: dict) -> None:
    frame = shell.pick_zone(_frame())
    if not shell.require(frame, spec["empty_message"]):
        return
    st.subheader("Weather and pollution in this file")
    columns = ["pm2_5", "pm10", "temperature_2m_mean", "relative_humidity_2m_mean", "wind_speed_10m_max", "precipitation_sum"]
    table = shell.correlation_table(frame, columns)
    st.markdown("**Correlation of daily means**")
    st.dataframe(table, use_container_width=True)
    st.caption("Correlation is not a cause. Weather fields come from the Open-Meteo archive joined to the CAMS day.")
    shell.scatter(spec, frame, "relative_humidity_2m_mean", "pm2_5", "PM2.5 and relative humidity", "zone")
    shell.scatter(spec, frame, "wind_speed_10m_max", "pm2_5", "PM2.5 and maximum wind speed", "zone")


def forecast(spec: dict) -> None:
    frame = _frame()
    metrics = shell.read_metrics()
    if not shell.require(frame, spec["empty_message"]):
        return
    st.subheader("Next-day PM2.5 from the saved model")
    st.caption(metrics.get("task", "Next-day PM2.5 regression"))
    zone = st.selectbox("Sampling zone", sorted(frame["zone"].unique()))
    history = frame[frame["zone"] == zone].sort_values("date")
    last = history.iloc[-1]
    st.write(f"Inputs default to the last stored day for this zone: {last['date'].date()}.")
    features = metrics.get("features") or []
    row = {}
    left, right = st.columns(2)
    for index, feature in enumerate(features):
        target = left if index % 2 == 0 else right
        with target:
            if feature == "zone":
                row[feature] = zone
            elif feature in history.columns and pd.api.types.is_numeric_dtype(history[feature]):
                row[feature] = st.number_input(feature, value=float(last[feature]), format="%.4f", key=f"f_{feature}")
            else:
                row[feature] = st.text_input(feature, value=str(last.get(feature, "")), key=f"f_{feature}")
    if st.button("Forecast next day", type="primary"):
        try:
            predicted = shell.score_model(spec["model_file"], row)
        except Exception as exc:
            st.error(f"The saved model could not score this input. {exc}")
            return
        shell.kpis(
            [
                ("Predicted PM2.5", f"{predicted:.1f} µg/m³"),
                ("PM2.5 band", shell.pm_band(predicted)),
                ("Test MAE", f"{metrics.get('test_mae', float('nan')):.2f}"),
            ]
        )
        st.caption("The band uses the PM2.5 breakpoints only. It is not a full official AQI. " + metrics.get("limitation", ""))
    if len(history) > 5:
        st.markdown("**Recent actual PM2.5 in this zone**")
        shell.line_chart(spec, history.tail(60), "date", "pm2_5", "Last 60 stored days")


def hotspots(spec: dict) -> None:
    frame = shell.pick_dates(_frame())
    if not shell.require(frame, spec["empty_message"]):
        return
    st.subheader("Zones ranked by mean PM2.5 in the selected dates")
    ranked = shell.rank_means(frame, "zone", "pm2_5")
    ranked["pm2_5"] = ranked["pm2_5"].round(2)
    shell.bar_chart(spec, ranked["zone"], ranked["pm2_5"], "Mean PM2.5")
    shell.show_table(ranked, file_name="airscope_hotspots.csv")
    st.caption("Equal values can mean two coordinates fell in one CAMS grid cell. This is not a ranking of official monitors.")
    latest = _latest(frame)
    shell.map_points(spec, latest, popup_cols=["zone", "pm2_5", "indicative_aqi"], value_col="pm2_5")


def reports(spec: dict) -> None:
    frame = shell.pick_zone(_frame())
    if not shell.require(frame, spec["empty_message"]):
        return
    latest = _latest(frame)
    lines = [
        f"Rows in filter: {len(frame)}",
        f"Zones: {frame['zone'].nunique()}",
        f"Date range: {frame['date'].min().date()} to {frame['date'].max().date()}",
        f"Mean PM2.5: {frame['pm2_5'].mean():.2f}",
        f"Mean indicative AQI: {frame['indicative_aqi'].mean():.1f}",
        "Source: Open-Meteo Air Quality API (CAMS), not CPCB station monitors.",
    ]
    for _, row in latest.sort_values("indicative_aqi", ascending=False).iterrows():
        lines.append(f"{row['zone']}: AQI {row['indicative_aqi']:.0f} ({row['aqi_category']}) on {row['date'].date()}")
    st.subheader("Report")
    for line in lines:
        st.markdown(f"- {line}")
    shell.pdf_download(spec, "Air quality summary", lines, "airscope_report.pdf")
    shell.show_table(latest, file_name="airscope_report_rows.csv")


def performance(spec: dict) -> None:
    st.subheader("Data and model performance")
    shell.quality_block(_frame(), "date", "zone")
    st.markdown(spec.get("quality_note", ""))
    shell.show_model_card()
    examples = shell.load_csv("outputs/predictions/test_examples.csv")
    if not examples.empty:
        st.markdown("**Held-out examples saved at training**")
        shell.show_table(examples, file_name="airscope_test_examples.csv")


def settings(spec: dict) -> None:
    shell.settings_page(
        spec,
        [
            "Primary file: data/processed/daily_air_quality.csv",
            "Origin: Open-Meteo CAMS air quality and the Open-Meteo weather archive.",
            "Indicative AQI is calculated in this project from daily means. It is not a CPCB bulletin.",
            "Several sampling zones can share one model cell, so equal readings are not two monitors.",
        ],
    )
