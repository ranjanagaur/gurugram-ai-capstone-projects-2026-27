"""TrafficPulse pages. The road file is OpenStreetMap. Counts are a labelled demonstration."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src import samples, shell, vision
from src.spec import SPEC

MENUS = [
    "Traffic Overview",
    "Live Traffic Data",
    "Traffic Map",
    "Road Network",
    "Vehicle Classification",
    "Peak Hour Analytics",
    "Congestion Analysis",
    "Traffic Forecasting",
    "Area Comparison",
    "Reports",
    "Model Performance",
    "Settings",
]


def main() -> None:
    shell.launch(
        SPEC,
        [
            ("Traffic Overview", overview),
            ("Live Traffic Data", live),
            ("Traffic Map", traffic_map),
            ("Road Network", network),
            ("Vehicle Classification", vehicles),
            ("Peak Hour Analytics", peaks),
            ("Congestion Analysis", congestion),
            ("Traffic Forecasting", forecast),
            ("Area Comparison", areas),
            ("Reports", reports),
            ("Model Performance", performance),
            ("Settings", settings),
        ],
    )


def roads() -> pd.DataFrame:
    return shell.load_csv("data/processed/major_roads.csv")


def demo() -> pd.DataFrame:
    frame = samples.traffic_demonstration()
    frame["when"] = pd.to_datetime(frame["when"])
    return frame


def overview(spec: dict) -> None:
    frame = roads()
    if not shell.require(frame, "Road file not found."):
        return
    shell.kpis(
        [
            ("Mapped road centres", f"{len(frame):,}"),
            ("Named roads", f"{frame['name'].replace('', pd.NA).dropna().nunique():,}" if "name" in frame.columns else "—"),
            ("Areas", str(frame["zone"].nunique()) if "zone" in frame.columns else "—"),
            ("Source", "OpenStreetMap"),
        ]
    )
    shell.map_points(spec, frame.sample(min(600, len(frame)), random_state=1), popup_cols=["name", "highway", "zone"], limit=600)
    counts = frame["highway"].value_counts()
    shell.bar_chart(spec, counts.index, counts.values, "OpenStreetMap road class in this extract")
    st.info(samples.TRAFFIC_LABEL + " Open it from Live Traffic Data. It is kept separate from this road inventory.")


def live(spec: dict) -> None:
    st.subheader("Live traffic")
    st.warning("No GMDA, ITMS, or CCTV feed is connected. This page cannot show live vehicle counts.")
    frame = demo()
    st.markdown(f"**Labelled demonstration profile** — {samples.TRAFFIC_LABEL}")
    latest = frame["when"].max()
    hour = frame[frame["when"] == latest]
    shell.kpis(
        [
            ("Demonstration hour", str(latest)),
            ("Roads in the profile", str(hour["road"].nunique())),
            ("Mean count that hour", f"{hour['vehicle_count'].mean():.0f}"),
        ]
    )
    shell.show_table(hour, file_name="trafficpulse_demonstration_hour.csv")


def traffic_map(spec: dict) -> None:
    frame = shell.pick_zone(roads())
    st.subheader("Road centres from OpenStreetMap")
    shell.map_points(spec, frame, popup_cols=["name", "highway", "zone", "surface"], limit=1200)
    st.caption("Points are road-centre samples, not congestion.")


def network(spec: dict) -> None:
    frame = shell.pick_zone(roads())
    if not shell.require(frame, "Road file not found."):
        return
    st.subheader("Road network inventory")
    counts = frame["highway"].fillna("unknown").value_counts()
    shell.bar_chart(spec, counts.index, counts.values, "Ways by highway class")
    named = frame[frame["name"].astype(str).str.len() > 0] if "name" in frame.columns else frame
    shell.show_table(named[["name", "highway", "zone", "surface", "lanes"]].head(400) if set(["name", "highway", "zone"]).issubset(frame.columns) else frame.head(400), file_name="trafficpulse_roads.csv")


def vehicles(spec: dict) -> None:
    st.subheader("Vehicle classification")
    st.warning("No vehicle-image model is trained in this project. Uploaded photos are measured, and no class such as car, bus, or truck is assigned.")
    upload = st.file_uploader("Road or traffic photograph", type=["jpg", "jpeg", "png", "webp"])
    if upload is None:
        return
    image = vision.decode_bgr(upload.getvalue())
    ok, message = vision.validate_image(image)
    if not ok:
        st.error(message)
        return
    import cv2

    st.image(cv2.cvtColor(image, cv2.COLOR_BGR2RGB), use_column_width=True)
    features = vision.appearance_features(image)
    shell.kpis([(key, str(value)) for key, value in list(features.items())[:4]])
    st.json(features)
    st.caption("Sharpness, colour, and edge share do not identify a vehicle type.")


def peaks(spec: dict) -> None:
    st.subheader("Peak hours in the demonstration profile")
    st.warning(samples.TRAFFIC_LABEL)
    frame = demo()
    frame["hour"] = frame["when"].dt.hour
    grouped = frame.groupby("hour", as_index=False)["vehicle_count"].mean()
    shell.bar_chart(spec, grouped["hour"], grouped["vehicle_count"].round(1), "Mean demonstration count by hour")
    top = grouped.sort_values("vehicle_count", ascending=False).head(3)
    st.write("Highest hours in this profile: " + ", ".join(f"{int(row.hour):02d}:00 ({row.vehicle_count:.0f})" for row in top.itertuples()))


def congestion(spec: dict) -> None:
    st.subheader("Demonstration counts by road")
    st.warning("This ranking uses the demonstration profile only. It is not observed congestion and not a camera feed.")
    frame = shell.pick_zone(demo())
    ranked = shell.rank_means(frame, "road", "vehicle_count")
    ranked["vehicle_count"] = ranked["vehicle_count"].round(1)
    shell.bar_chart(spec, ranked["road"], ranked["vehicle_count"], "Mean demonstration count")
    shell.show_table(ranked, file_name="trafficpulse_demonstration_rank.csv")


def forecast(spec: dict) -> None:
    st.subheader("Forecast on the demonstration profile")
    st.warning(samples.TRAFFIC_LABEL + " Do not use the result as a Gurugram traffic forecast.")
    frame = demo().sort_values(["road", "when"])
    road = st.selectbox("Road in the demonstration profile", sorted(frame["road"].unique()))
    series = frame[frame["road"] == road].copy()
    series["next_count"] = series["vehicle_count"].shift(-1)
    series["hour"] = series["when"].dt.hour
    usable = series.dropna(subset=["next_count"])
    if len(usable) < 30:
        st.info("Not enough demonstration rows.")
        return
    from sklearn.linear_model import LinearRegression
    from sklearn.metrics import mean_absolute_error

    cut = int(len(usable) * 0.8)
    train, test = usable.iloc[:cut], usable.iloc[cut:]
    model = LinearRegression()
    model.fit(train[["vehicle_count", "hour"]], train["next_count"])
    predicted = model.predict(test[["vehicle_count", "hour"]])
    baseline = [train["next_count"].mean()] * len(test)
    shell.kpis(
        [
            ("Test MAE", f"{mean_absolute_error(test['next_count'], predicted):.1f}"),
            ("Mean baseline MAE", f"{mean_absolute_error(test['next_count'], baseline):.1f}"),
            ("Test hours", str(len(test))),
        ]
    )
    st.caption("The split is the last 20 percent of this short demonstration series. A lower MAE than the mean still does not make the series real traffic.")
    shell.line_chart(spec, series, "when", "vehicle_count", road)


def areas(spec: dict) -> None:
    st.subheader("Area comparison")
    roads_frame = roads()
    counts = roads_frame["zone"].value_counts()
    shell.bar_chart(spec, counts.index, counts.values, "OpenStreetMap road centres by sampling zone")
    st.caption("More road centres means a denser extract in this file, not more traffic.")
    st.warning(samples.TRAFFIC_LABEL)
    demo_means = shell.rank_means(demo(), "zone", "vehicle_count")
    shell.bar_chart(spec, demo_means["zone"], demo_means["vehicle_count"].round(1), "Mean demonstration count by zone")


def reports(spec: dict) -> None:
    frame = roads()
    lines = [
        f"OpenStreetMap road centres: {len(frame)}",
        "No live vehicle feed is connected.",
        samples.TRAFFIC_LABEL,
        f"Demonstration rows: {len(demo())}",
    ]
    st.subheader("Report")
    for line in lines:
        st.markdown(f"- {line}")
    shell.pdf_download(spec, "Traffic inventory summary", lines, "trafficpulse_report.pdf")


def performance(spec: dict) -> None:
    st.subheader("Model performance")
    st.info(
        "No model was trained on counted Gurugram vehicles, because that series was not available. "
        "The forecasting page fits a linear model only on the labelled demonstration profile and shows its error there."
    )
    shell.quality_block(roads(), zone_col="zone")


def settings(spec: dict) -> None:
    shell.settings_page(
        spec,
        [
            "Road inventory: data/processed/major_roads.csv from OpenStreetMap.",
            "Demonstration counts: data/sample/demonstration_traffic.csv.",
            "Do not describe either file as GMDA CCTV or ITMS.",
        ],
    )
