"""ClassSense. Classroom rows are a labelled synthetic exercise. The saved model is a Belgian reference house."""

from __future__ import annotations

import pandas as pd
import streamlit as st
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score

from src import samples, shell
from src.spec import SPEC

MENUS = [
    "Smart Classroom Dashboard",
    "Classroom Explorer",
    "Energy Monitoring",
    "Occupancy Analysis",
    "Equipment Usage",
    "Consumption Trends",
    "Energy Forecast",
    "Efficiency Recommendations",
    "Classroom Comparison",
    "Reports",
    "Model Performance",
    "Settings",
]


def main() -> None:
    shell.launch(
        SPEC,
        [
            ("Smart Classroom Dashboard", dashboard),
            ("Classroom Explorer", explorer),
            ("Energy Monitoring", energy),
            ("Occupancy Analysis", occupancy),
            ("Equipment Usage", equipment),
            ("Consumption Trends", trends),
            ("Energy Forecast", forecast),
            ("Efficiency Recommendations", tips),
            ("Classroom Comparison", compare),
            ("Reports", reports),
            ("Model Performance", performance),
            ("Settings", settings),
        ],
    )


def rooms() -> pd.DataFrame:
    frame = samples.classroom_demonstration()
    frame["date"] = pd.to_datetime(frame["date"])
    return frame


def _banner() -> None:
    st.warning(samples.CLASSROOM_LABEL)


def dashboard(spec: dict) -> None:
    _banner()
    frame = rooms()
    shell.kpis(
        [
            ("Classrooms", str(frame["classroom"].nunique())),
            ("School-day rows", f"{len(frame):,}"),
            ("Mean kWh", f"{frame['kwh'].mean():.2f}"),
            ("Mean occupancy", f"{frame['occupancy_percent'].mean():.0f}%"),
        ]
    )
    latest = frame.sort_values("date").groupby("classroom", as_index=False).tail(1)
    shell.bar_chart(spec, latest["classroom"], latest["kwh"], "kWh on the last synthetic day")


def explorer(spec: dict) -> None:
    _banner()
    frame = rooms()
    room = st.selectbox("Classroom", ["All"] + sorted(frame["classroom"].unique()))
    if room != "All":
        frame = frame[frame["classroom"] == room]
    shell.show_table(frame.sort_values("date", ascending=False), file_name="classsense_rooms.csv")


def energy(spec: dict) -> None:
    _banner()
    frame = rooms()
    room = st.selectbox("Classroom", sorted(frame["classroom"].unique()), key="energy_room")
    one = frame[frame["classroom"] == room]
    shell.line_chart(spec, one, "date", "kwh", f"Synthetic kWh — {room}")
    shell.kpis([("Mean kWh", f"{one['kwh'].mean():.2f}"), ("Max kWh", f"{one['kwh'].max():.2f}")])


def occupancy(spec: dict) -> None:
    _banner()
    st.caption("Occupancy in this file is part of the synthetic exercise. It is not a camera count from a classroom.")
    frame = rooms()
    shell.scatter(spec, frame, "occupancy_percent", "kwh", "Synthetic occupancy and kWh", "classroom")


def equipment(spec: dict) -> None:
    _banner()
    frame = rooms()
    means = shell.rank_means(frame, "classroom", "equipment_hours")
    shell.bar_chart(spec, means["classroom"], means["equipment_hours"].round(2), "Mean equipment hours in the synthetic file")


def trends(spec: dict) -> None:
    _banner()
    frame = rooms()
    daily = frame.groupby("date", as_index=False)["kwh"].sum()
    shell.line_chart(spec, daily, "date", "kwh", "Sum of synthetic classroom kWh by day")


def forecast(spec: dict) -> None:
    _banner()
    st.caption("This forecast is fit on the synthetic classroom file. It is separate from the Belgian reference model on the performance page.")
    frame = rooms().sort_values(["classroom", "date"])
    room = st.selectbox("Classroom", sorted(frame["classroom"].unique()), key="forecast_room")
    one = frame[frame["classroom"] == room].copy()
    one["next_kwh"] = one["kwh"].shift(-1)
    usable = one.dropna()
    cut = int(len(usable) * 0.8)
    train, test = usable.iloc[:cut], usable.iloc[cut:]
    model = LinearRegression().fit(train[["kwh", "occupancy_percent"]], train["next_kwh"])
    predicted = model.predict(test[["kwh", "occupancy_percent"]])
    baseline = [train["next_kwh"].mean()] * len(test)
    shell.kpis(
        [
            ("Test MAE", f"{mean_absolute_error(test['next_kwh'], predicted):.3f}"),
            ("Mean baseline MAE", f"{mean_absolute_error(test['next_kwh'], baseline):.3f}"),
            ("Test R²", f"{r2_score(test['next_kwh'], predicted):.3f}"),
        ]
    )
    st.caption("Quote these errors only as a check of the synthetic series.")


def tips(spec: dict) -> None:
    _banner()
    frame = rooms()
    means = frame.groupby("classroom")[["kwh", "equipment_hours", "occupancy_percent"]].mean().reset_index()
    busiest = means.sort_values("kwh", ascending=False).iloc[0]
    st.markdown(f"- In the synthetic file, **{busiest['classroom']}** has the highest mean kWh ({busiest['kwh']:.2f}).")
    st.markdown("- A real saving needs a meter on that room. This list does not say the school is wasting electricity.")
    st.markdown("- Labs with longer equipment hours are the first places to check unused machines, once a real log exists.")
    shell.show_table(means.round(2), file_name="classsense_means.csv")


def compare(spec: dict) -> None:
    _banner()
    means = shell.rank_means(rooms(), "classroom", "kwh")
    shell.bar_chart(spec, means["classroom"], means["kwh"].round(2), "Mean synthetic kWh by classroom")
    buildings = shell.rank_means(rooms(), "building", "kwh")
    shell.bar_chart(spec, buildings["building"], buildings["kwh"].round(2), "Mean synthetic kWh by block")


def reports(spec: dict) -> None:
    frame = rooms()
    lines = [
        samples.CLASSROOM_LABEL,
        f"Rows: {len(frame)}",
        f"Classrooms: {frame['classroom'].nunique()}",
        f"Mean kWh: {frame['kwh'].mean():.2f}",
        "The saved joblib model is the UCI Belgian house, described on the model page.",
    ]
    st.subheader("Report")
    for line in lines:
        st.markdown(f"- {line}")
    shell.pdf_download(spec, "Synthetic classroom summary", lines, "classsense_report.pdf")


def performance(spec: dict) -> None:
    st.subheader("Reference model — not the school")
    st.warning("The card below is the UCI Appliances Energy Prediction house in Stambruges, Belgium. Do not present it as DPS classroom performance.")
    shell.show_model_card()
    reference = shell.load_csv("data/processed/reference_hourly_energy.csv")
    shell.quality_block(reference, "date")


def settings(spec: dict) -> None:
    shell.settings_page(
        spec,
        [
            "Synthetic classrooms: data/sample/synthetic_classrooms.csv",
            "Belgian reference series: data/processed/reference_hourly_energy.csv",
            "Keep the two files apart when you speak about results.",
        ],
    )
