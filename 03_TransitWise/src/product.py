"""TransitWise pages. Stops, routes, and shapes come from the GTFS extract."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src import shell
from src.spec import SPEC

MENUS = [
    "Mobility Dashboard",
    "Route Explorer",
    "Bus Stop Finder",
    "Transport Map",
    "Accessibility Analysis",
    "Route Coverage",
    "Demand Analysis",
    "Public Transport Insights",
    "Recommendations",
    "Reports",
    "Data Sources",
    "Settings",
]


def main() -> None:
    shell.launch(
        SPEC,
        [
            ("Mobility Dashboard", dashboard),
            ("Route Explorer", routes_page),
            ("Bus Stop Finder", finder),
            ("Transport Map", transport_map),
            ("Accessibility Analysis", access),
            ("Route Coverage", coverage),
            ("Demand Analysis", demand),
            ("Public Transport Insights", insights),
            ("Recommendations", recommendations),
            ("Reports", reports),
            ("Data Sources", sources),
            ("Settings", settings),
        ],
    )


def stops() -> pd.DataFrame:
    return shell.load_csv("data/processed/stops.csv")


def routes() -> pd.DataFrame:
    return shell.load_csv("data/processed/routes.csv")


def dashboard(spec: dict) -> None:
    frame = stops()
    route_frame = routes()
    if not shell.require(frame, "Stop file not found."):
        return
    shell.kpis(
        [
            ("Stops", f"{len(frame):,}"),
            ("Routes", f"{len(route_frame):,}"),
            ("Scheduled trip links", f"{int(frame['trips'].sum()):,}" if "trips" in frame.columns else "—"),
            ("Areas", str(frame["zone"].nunique())),
        ]
    )
    st.caption("Trip counts are scheduled GTFS trips that list the stop. They are not passenger counts, and bus positions are not live.")
    query = st.text_input("Find a stop", placeholder="Type a stop name")
    shown = frame
    if query:
        shown = frame[frame["stop_name"].astype(str).str.contains(query, case=False, na=False)]
    shell.map_points(spec, shown.head(400), popup_cols=["stop_name", "zone", "trips"], value_col="trips", limit=400)
    ranked = shell.rank_means(frame, "zone", "trips")
    shell.bar_chart(spec, ranked["zone"], ranked["trips"].round(0), "Mean scheduled trips by sampling zone")


def routes_page(spec: dict) -> None:
    frame = routes()
    if not shell.require(frame, "Route file not found."):
        return
    query = st.text_input("Search route name or description")
    work = frame
    if query:
        mask = False
        for column in ("route_short_name", "route_long_name", "route_desc"):
            if column in work.columns:
                mask = mask | work[column].astype(str).str.contains(query, case=False, na=False)
        work = work[mask]
    st.subheader(f"{len(work)} routes")
    shell.show_table(work, file_name="transitwise_routes.csv")
    if work.empty:
        return
    label = st.selectbox("Draw a route shape", work["route_short_name"].astype(str) + " — " + work["route_id"].astype(str))
    route_id = label.split(" — ")[-1]
    lines = _shapes(route_id)
    shell.map_lines(spec, lines, "Shape from the GTFS shapes file for this route. It is the scheduled path, not a live bus.")


def _shapes(route_id: str) -> list[list[tuple[float, float]]]:
    trips_path = shell.ROOT / "data" / "raw" / "gtfs" / "trips.txt"
    shapes_path = shell.ROOT / "data" / "raw" / "gtfs" / "shapes.txt"
    if not trips_path.exists() or not shapes_path.exists():
        return []
    trips = pd.read_csv(trips_path, usecols=["route_id", "shape_id"])
    shape_ids = trips.loc[trips["route_id"].astype(str) == str(route_id), "shape_id"].dropna().astype(str).unique()[:2]
    if len(shape_ids) == 0:
        return []
    shapes = pd.read_csv(shapes_path)
    lines = []
    for shape_id in shape_ids:
        points = shapes[shapes["shape_id"].astype(str) == shape_id].sort_values("shape_pt_sequence")
        if points.empty:
            continue
        lines.append(list(zip(points["shape_pt_lat"], points["shape_pt_lon"])))
    return lines


def finder(spec: dict) -> None:
    frame = stops()
    if not shell.require(frame, "Stop file not found."):
        return
    st.subheader("Find a stop")
    query = st.text_input("Stop name")
    work = frame
    if query:
        work = work[work["stop_name"].astype(str).str.contains(query, case=False, na=False)]
    zones = shell.load_csv("data/processed/sampling_zones.csv")
    place = st.selectbox("Near a sampling centre", ["Type coordinates instead"] + zones["zone"].astype(str).tolist())
    if place == "Type coordinates instead":
        lat = st.number_input("Latitude", value=28.4595, format="%.5f")
        lon = st.number_input("Longitude", value=77.0266, format="%.5f")
    else:
        row = zones[zones["zone"] == place].iloc[0]
        lat, lon = float(row["latitude"]), float(row["longitude"])
    distances = work.apply(lambda row: shell.haversine_km(lat, lon, row["latitude"], row["longitude"]), axis=1)
    nearby = work.copy()
    nearby["km_away"] = distances.round(2)
    nearby = nearby.sort_values("km_away").head(12)
    st.caption("Distance is from the point you chose to the stop coordinate in the GTFS file.")
    shell.show_table(nearby, file_name="transitwise_nearby_stops.csv")
    shell.map_points(spec, nearby, popup_cols=["stop_name", "trips", "km_away", "zone"], value_col="trips")


def transport_map(spec: dict) -> None:
    frame = shell.pick_zone(stops())
    st.subheader("Stops in the GTFS extract")
    shell.map_points(spec, frame, popup_cols=["stop_name", "zone", "trips", "routes_serving"], value_col="trips", limit=1200)
    st.caption("Marker colour follows scheduled trips at the stop. A stop with more trips is not a count of people boarding.")


def access(spec: dict) -> None:
    st.subheader("Accessibility")
    st.info("This GTFS extract has no wheelchair_boarding field, so the app does not claim that a stop is accessible.")
    shell.ensure_table(
        "access_notes",
        {"saved_at": "TEXT", "stop_name": "TEXT", "zone": "TEXT", "note": "TEXT", "data_origin": "TEXT"},
    )
    with st.form("access"):
        stop_name = st.text_input("Stop")
        zone = st.text_input("Area")
        note = st.text_area("What you checked on site")
        if st.form_submit_button("Save note"):
            if stop_name.strip() and note.strip():
                shell.insert_row(
                    "access_notes",
                    {
                        "saved_at": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M"),
                        "stop_name": stop_name.strip(),
                        "zone": zone.strip(),
                        "note": note.strip(),
                        "data_origin": "student_observation",
                    },
                )
                st.success("Saved on this computer. It was not sent to a transport authority.")
    shell.show_table(shell.read_table("access_notes"), file_name="transitwise_access_notes.csv")


def coverage(spec: dict) -> None:
    frame = stops()
    if not shell.require(frame, "Stop file not found."):
        return
    st.subheader("Where scheduled stops fall")
    counts = frame["zone"].value_counts()
    shell.bar_chart(spec, counts.index, counts.values, "Stops by sampling zone")
    st.caption("A sampling zone with fewer stops in this file is not proof that the neighbourhood has no service. Stops were assigned to the nearest sampling centre.")


def demand(spec: dict) -> None:
    st.subheader("Scheduled service, not passenger demand")
    st.warning("Passenger counts were not in the GTFS extract. The chart is scheduled trips per stop, not how many people travelled.")
    frame = shell.pick_zone(stops())
    if not shell.require(frame, "Stop file not found."):
        return
    shell.kpis(
        [
            ("Stops in filter", f"{len(frame):,}"),
            ("Median scheduled trips", f"{frame['trips'].median():.0f}"),
            ("Highest scheduled trips", f"{frame['trips'].max():.0f}"),
        ]
    )
    top = frame.sort_values("trips", ascending=False).head(15)
    shell.bar_chart(spec, top["stop_name"], top["trips"], "Fifteen stops with the most scheduled trips in this filter")


def insights(spec: dict) -> None:
    frame = stops()
    route_frame = routes()
    if not shell.require(frame, "Stop file not found."):
        return
    top = frame.sort_values("trips", ascending=False).iloc[0]
    thin = frame.sort_values("trips").iloc[0]
    st.markdown(f"- Most scheduled trips: **{top['stop_name']}** ({int(top['trips'])} trips, {top['zone']}).")
    st.markdown(f"- Fewest scheduled trips among listed stops: **{thin['stop_name']}** ({int(thin['trips'])}).")
    st.markdown(f"- Routes in the extract: **{len(route_frame)}**.")
    st.caption("These statements describe the timetable file only.")
    metrics = shell.read_metrics()
    if metrics.get("interpretation"):
        st.info(metrics["interpretation"])


def recommendations(spec: dict) -> None:
    frame = stops()
    if not shell.require(frame, "Stop file not found."):
        return
    st.subheader("Places with thinner scheduled service")
    st.caption("A recommendation here means the GTFS file lists fewer trips. It is not a ridership recommendation and it does not move a bus.")
    by_zone = frame.groupby("zone", as_index=False)["trips"].median().sort_values("trips")
    shell.bar_chart(spec, by_zone["zone"], by_zone["trips"], "Median scheduled trips by zone")
    zone = st.selectbox("Zone", by_zone["zone"].tolist())
    local = frame[frame["zone"] == zone].sort_values("trips").head(8)
    shell.show_table(local[["stop_name", "trips", "routes_serving", "latitude", "longitude"]], file_name="transitwise_thin_stops.csv")


def reports(spec: dict) -> None:
    frame = stops()
    lines = [
        f"Stops: {len(frame)}",
        f"Routes: {len(routes())}",
        "Source: unofficial Gurugram GTFS extract of scheduled service.",
        "Live bus positions and passenger counts are not in this application.",
    ]
    if not frame.empty:
        lines.append(f"Median scheduled trips per stop: {frame['trips'].median():.0f}")
    st.subheader("Report")
    for line in lines:
        st.markdown(f"- {line}")
    shell.pdf_download(spec, "Public transport summary", lines, "transitwise_report.pdf")


def sources(spec: dict) -> None:
    st.subheader("Data sources")
    shell.quality_block(stops(), zone_col="zone")
    st.markdown("Route shapes are read from `data/raw/gtfs/shapes.txt` through `trips.txt`.")
    st.markdown("The model that guesses trips from coordinates is weak. Its card is below.")
    shell.show_model_card()


def settings(spec: dict) -> None:
    shell.settings_page(
        spec,
        [
            "Stops: data/processed/stops.csv",
            "Routes: data/processed/routes.csv",
            "Shapes: data/raw/gtfs/shapes.txt",
            "Accessibility notes stay in database/local.db and are not sent to an agency.",
        ],
    )
