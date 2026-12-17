"""Home screen, saved class log, and a help box that answers from the loaded file."""

from __future__ import annotations

from datetime import date, datetime

import pandas as pd
import streamlit as st

CIVIC_RULES = [
    ("waste", ["garbage", "trash", "dump", "waste", "litter", "bin", "kachra"]),
    ("water", ["water", "supply", "tap", "pipeline", "sewage", "tanker"]),
    ("road", ["pothole", "road", "street", "footpath", "signal"]),
    ("drainage", ["drain", "waterlogging", "flood", "gutter", "rainwater"]),
    ("streetlight", ["light", "streetlight", "dark", "lamp"]),
    ("park", ["park", "garden", "playground", "tree"]),
]

BINS = {
    "Banana peel": ("Wet waste", "Food scraps go in wet waste."),
    "Rajma rice": ("Wet waste", "Cooked food goes in wet waste."),
    "Notebook paper": ("Recyclable", "Clean paper can be kept for recycling."),
    "Plastic bottle": ("Recyclable", "An empty bottle is recyclable. Rinse it first."),
    "Chip packet": ("Dry waste", "Foil packets stay in dry waste. They are not paper recycling."),
    "Battery": ("Keep separate", "A battery does not go in wet or dry waste. Store it for a collection point."),
    "Tea cup": ("Wet waste", "A used cup with liquid goes in wet waste."),
}

HEALTH = {
    "Good": "Little expected effect for a day in this band.",
    "Satisfactory": "Sensitive people may feel mild discomfort.",
    "Moderate": "People with asthma, lung disease or heart disease may feel breathing discomfort.",
    "Poor": "Longer exposure may discomfort most people.",
    "Very Poor": "Longer exposure may lead to respiratory illness.",
    "Severe": "Healthy people may be affected. This is a category line, not a medical diagnosis.",
}


def _root():
    from src.kit import ROOT
    return ROOT


def log_path():
    path = _root() / "data" / "collected" / "class_log.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def read_log() -> pd.DataFrame:
    path = log_path()
    if not path.exists() or path.stat().st_size < 5:
        return pd.DataFrame()
    return pd.read_csv(path)


def save_log(row: dict) -> int:
    existing = read_log()
    row = dict(row)
    row["saved_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    row["data_origin"] = "student_observation"
    number = len(existing) + 1
    row["log_number"] = number
    updated = pd.concat([existing, pd.DataFrame([row])], ignore_index=True)
    updated.to_csv(log_path(), index=False)
    return number


def result_card(title: str, lines: list[str]) -> None:
    body = "".join(f"<div style='margin-top:6px'>{line}</div>" for line in lines)
    st.markdown(f'<div class="result"><p class="kicker">{title}</p>{body}</div>', unsafe_allow_html=True)


def zones(frame: pd.DataFrame) -> list[str]:
    if "zone" not in frame.columns:
        return []
    return sorted(frame["zone"].dropna().astype(str).unique().tolist())


def bar(spec: dict, labels, values, title: str) -> None:
    import plotly.express as px
    figure = px.bar(x=list(labels), y=list(values), title=title)
    figure.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color=spec["colors"]["ink"],
        margin=dict(l=10, r=10, t=48, b=80),
        xaxis_title="",
        yaxis_title="",
    )
    figure.update_xaxes(tickangle=-30)
    st.plotly_chart(figure, use_container_width=True)


def ask_box(pairs: list[tuple[str, str]]) -> None:
    st.markdown("**Ask this project**")
    st.caption("Each answer is calculated from the file loaded in this app. The row it used is named in the answer.")
    labels = [text for text, _ in pairs]
    picked = st.selectbox("Question", labels, label_visibility="collapsed")
    for text, answer in pairs:
        if text == picked:
            st.info(answer)


def recent(spec: dict) -> None:
    frame = read_log()
    st.markdown("**Saved on this computer**")
    if frame.empty:
        st.caption("Nothing has been saved yet. Use the form above. The row stays in data/collected/class_log.csv.")
        return
    show = frame.tail(8).iloc[::-1]
    st.dataframe(show, use_container_width=True, hide_index=True)
    st.download_button(
        "Download the class log",
        data=frame.to_csv(index=False).encode("utf-8"),
        file_name=f"{spec['title']}_class_log.csv",
        mime="text/csv",
    )


def pm_band(value: float) -> str:
    if value <= 30:
        return "Good"
    if value <= 60:
        return "Satisfactory"
    if value <= 90:
        return "Moderate"
    if value <= 120:
        return "Poor"
    if value <= 250:
        return "Very Poor"
    return "Severe"


def rain_word(mm: float) -> str:
    if mm <= 0:
        return "Dry"
    if mm < 7.6:
        return "Light"
    if mm < 35.6:
        return "Moderate"
    if mm < 64.5:
        return "Heavy"
    return "Very heavy"


def photo_check() -> dict | None:
    upload = st.file_uploader("Photograph", type=["jpg", "jpeg", "png", "webp"])
    if upload is None:
        st.caption("Add a photograph when you have one. You can still save a written record below.")
        return None
    import cv2
    import numpy as np
    raw = np.frombuffer(upload.getvalue(), dtype=np.uint8)
    image = cv2.imdecode(raw, cv2.IMREAD_COLOR)
    if image is None:
        st.error("That file could not be read as an image.")
        return None
    st.image(cv2.cvtColor(image, cv2.COLOR_BGR2RGB), use_container_width=True)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    sharpness = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    edges = cv2.Canny(gray, 80, 160)
    edge_share = float((edges > 0).mean())
    left, right = st.columns(2)
    left.metric("Sharpness", f"{sharpness:.0f}")
    right.metric("Edge share", f"{edge_share:.3f}")
    sharp_enough = sharpness >= 80
    if sharp_enough:
        st.success("Sharp enough to keep.")
    else:
        st.warning("This photo is soft. Take it again, closer to the subject.")
    return {"file_name": upload.name, "sharpness": round(sharpness, 1), "edge_share": round(edge_share, 3), "sharp_enough": "yes" if sharp_enough else "no"}


def menu_for(spec: dict, frame: pd.DataFrame) -> list[str]:
    kind = spec.get("insight_kind")
    items = ["Home"]
    if frame is not None and not frame.empty and kind != "collected":
        items.append("Reference data" if kind in {"energy", "retail"} else "Public data")
    lat = spec.get("lat_col", "latitude")
    if frame is not None and not frame.empty and lat in frame.columns and frame[lat].notna().any():
        items.append("Map")
    if (_root() / "models" / "metrics.json").exists():
        items.append("Model")
    items.extend(["Help", "About"])
    return items


def help_page(spec: dict) -> None:
    st.subheader("How to present this in three minutes")
    for step in HELP.get(spec["title"], HELP["default"]):
        st.markdown(f"- {step}")
    st.markdown("**What the menus are**")
    st.markdown("- Home is the decision and the place to save a record.")
    st.markdown("- Public data, or Reference data, is the file taken from the internet.")
    st.markdown("- Map shows places. A marker is one record, not a whole sector.")
    st.markdown("- Model is the score from the held-out test. Help answers only from the loaded file.")
    st.caption("Mentor: Ms. Ranjana Gaur · Delhi Public School Sushant Lok, Gurugram")


HELP = {
    "default": [
        "Open Home and read the result card aloud.",
        "Save the example that is already filled in.",
        "Open Ask this project and read one answer, including the row it used.",
        "Close by saying what this app keeps on this computer and what it does not send out.",
    ],
    "AirScope": [
        "Read today's category and the zone with the highest PM2.5.",
        "Say the numbers are CAMS model fields from Open-Meteo, not a CPCB station bulletin.",
        "Enter a PM2.5 value, save it, and read the category of that entry beside the zone mean.",
        "Open Model and say the next-day model beat the historical average on the held-out days.",
    ],
    "TrafficPulse": [
        "Show the road classes. Say this file has no vehicle speed.",
        "Save one road as moving, slow or stopped.",
        "The saved word is the class observation. It is the part Google Maps gets from live traffic, and the part this project collects itself.",
    ],
    "TransitWise": [
        "Search a stop and read its scheduled trips.",
        "Save a ride with the minutes you waited.",
        "Say the model is no better than the average, so the timetable and the wait log are the result.",
    ],
    "RoadCare AI": [
        "Upload a road photo and read whether it is sharp enough.",
        "Choose what you saw and save it. The app does not name a pothole by itself.",
        "Show the saved list. That list is the class road register.",
    ],
    "RainRoute": [
        "Read the rainfall word for the latest day. The word for tomorrow uses yesterday's rain, because that beat the random forest.",
        "Save a note that a road did or did not hold water, and show the millimetres on that day.",
        "That join is the project. The rainfall file alone cannot say a road flooded.",
    ],
    "JalTrack": [
        "Pick a well and read the latest depth in metres below ground.",
        "Save a new level and the tap hours as two separate numbers.",
        "Open Model and say the level model beat the average. It does not predict supply hours.",
    ],
    "CleanGurugram": [
        "Name the zone with the fewest mapped facilities.",
        "Save an overflow with a status.",
        "The map then has public facilities and the class spots together.",
    ],
    "GreenMap AI": [
        "Name the zone with the largest mapped green area.",
        "Save a visit, morning or evening, and whether the place was usable.",
        "The visit count is the class record. The area is the map record.",
    ],
    "ClassSense": [
        "Enter a classroom and a meter reading. The result compares it with the readings saved for that room.",
        "Open Reference data only if asked how the method was practised. That file is one house in Belgium.",
        "Do not call the Belgian figure the school's electricity use.",
    ],
    "FoodWise": [
        "Leave the example meal or type a real one. Read the waste percent and the rupees.",
        "Save it. The chart grows from saved meals.",
        "Say which dish to prepare less of when waste is over 20 percent.",
    ],
    "LibraryLens": [
        "Type a title or subject and read five works that share a subject.",
        "Mark whether the school has a copy and save that mark.",
        "Say precision at 5 is about a shared subject, not whether a student will like the book.",
    ],
    "AquaClass": [
        "Enter the tap, the TDS, and whether smell and colour are fine.",
        "Read pass or retest. The starting TDS limit is 500 mg/L, and you can change it.",
        "Save it. The list shows which tap failed the last check.",
    ],
    "BinSmart": [
        "Pick an item and read the bin and the reason.",
        "Save the sort. Use the quiz once if the examiner asks for a second action.",
        "A photograph can be saved with the record. The photograph does not choose the bin.",
    ],
    "PlantPal": [
        "Upload a leaf photo and read whether it is sharp enough.",
        "Type the plant name, where it is, and the next check date, then save.",
        "The register lists plants due for a check. It does not name a disease.",
    ],
    "DustWatch": [
        "Name the zone with the most mapped construction.",
        "Save a dust note: low, moderate or high.",
        "Say the map count is not a PM2.5 reading. The severity is the note the class saved.",
    ],
    "ShopSmart": [
        "Enter item, sold, left, and the reorder point. Read whether to order.",
        "That order uses the class rule. Open Model and say the UK forecast was worse than the average, so it is not used.",
    ],
    "ParkPulse": [
        "Name the largest mapped park.",
        "Save a visit with morning or evening.",
        "The visit chart is the class record. Visitor counts are not in the map file.",
    ],
    "CivicVoice": [
        "Read the example sentence. Show the category the word list suggests and the words that matched.",
        "Save it and read the school log number.",
        "Say this log is not filed with MCG. The status can be updated by saving a new row.",
    ],
}


def _counts(frame: pd.DataFrame, column: str) -> pd.Series:
    if frame.empty or column not in frame.columns:
        return pd.Series(dtype=int)
    return frame[column].astype(str).value_counts()


def home(spec: dict, frame: pd.DataFrame) -> None:
    title = spec["title"]
    handler = {
        "AirScope": air_home,
        "TrafficPulse": traffic_home,
        "TransitWise": transit_home,
        "RoadCare AI": road_home,
        "RainRoute": rain_home,
        "JalTrack": jal_home,
        "CleanGurugram": clean_home,
        "GreenMap AI": green_home,
        "ClassSense": class_home,
        "FoodWise": food_home,
        "LibraryLens": library_home,
        "AquaClass": aqua_home,
        "BinSmart": bin_home,
        "PlantPal": plant_home,
        "DustWatch": dust_home,
        "ShopSmart": shop_home,
        "ParkPulse": park_home,
        "CivicVoice": civic_home,
    }.get(title)
    if handler is None:
        st.info("This home screen is not configured.")
        return
    handler(spec, frame)
    recent(spec)


def air_home(spec, frame):
    day = frame[frame["date"] == frame["date"].max()] if "date" in frame.columns else frame
    mean_pm = float(day["pm2_5"].mean()) if "pm2_5" in day.columns else 0
    band = pm_band(mean_pm)
    by_zone = day.groupby("zone")["pm2_5"].mean().sort_values(ascending=False) if {"zone", "pm2_5"}.issubset(day.columns) else pd.Series(dtype=float)
    when = str(day["date"].max().date()) if "date" in day.columns and day["date"].notna().any() else "the latest day"
    result_card("Decision", [
        f"On {when} the average PM2.5 across the loaded zones is {mean_pm:.0f} µg/m³, category {band}.",
        HEALTH[band],
        f"Highest zone that day: {by_zone.index[0]} ({by_zone.iloc[0]:.0f})." if len(by_zone) else "",
        "These are CAMS fields from Open-Meteo, not a CPCB station bulletin.",
    ])
    if len(by_zone):
        bar(spec, by_zone.index, by_zone.values, f"PM2.5 on {when}")
    area = zones(frame) or ["Central Gurugram"]
    left, right = st.columns(2)
    with left:
        zone = st.selectbox("Zone", area)
        reading = st.number_input("PM2.5 you measured (µg/m³)", min_value=0.0, value=85.0, step=1.0)
    with right:
        note = st.text_input("Where you stood", value="School gate")
    entered_band = pm_band(reading)
    zone_mean = float(frame.loc[frame["zone"].astype(str) == zone, "pm2_5"].mean()) if "pm2_5" in frame.columns else reading
    result_card("Result for this entry", [
        f"{reading:.0f} µg/m³ is {entered_band}. {HEALTH[entered_band]}",
        f"The loaded mean for {zone} is {zone_mean:.0f} µg/m³. Your entry is {reading - zone_mean:+.0f} against that mean.",
    ])
    if st.button("Save this reading", type="primary"):
        number = save_log({"zone": zone, "pm2_5": reading, "category": entered_band, "place": note, "project": "AirScope"})
        st.success(f"Saved as AS-{number:03d}.")
    if len(by_zone):
        ask_box([
            (f"Which zone is highest on {when}?", f"{by_zone.index[0]} at {by_zone.iloc[0]:.0f} µg/m³. Source: the latest date in daily_air_quality.csv."),
            ("How many zone-days are Poor or worse?", _air_poor(frame)),
        ])


def _air_poor(frame):
    if "aqi_category" not in frame.columns:
        return "The category column is not in the file."
    poor = frame["aqi_category"].isin(["Poor", "Very Poor", "Severe"]).sum()
    return f"{int(poor)} of {len(frame)} zone-days are Poor, Very Poor or Severe. Source: aqi_category in the loaded file."


def traffic_home(spec, frame):
    counts = _counts(frame, "highway")
    result_card("Decision", [
        f"The file has {len(frame):,} major roads." + (f" Most common class: {counts.index[0]} ({int(counts.iloc[0])})." if len(counts) else ""),
        "There is no live speed in this file. A moving, slow or stopped mark comes from the record you save.",
    ])
    if len(counts):
        bar(spec, counts.index, counts.values, "Roads by class")
    area = zones(frame) or ["Central Gurugram"]
    road = st.text_input("Road", value="Golf Course Road")
    zone = st.selectbox("Area", area)
    condition = st.selectbox("What you saw", ["Moving", "Slow", "Stopped"])
    when = st.selectbox("When", ["Morning", "Evening"])
    advice = {
        "Moving": "Logged as moving.",
        "Slow": "Leave extra time on this road.",
        "Stopped": "Logged as stopped. Use another road if you can.",
    }[condition]
    result_card("Result for this entry", [f"{road}, {when}: {condition}. {advice}", "This is your observation. The map file names the road and does not contain a speed."])
    if st.button("Save this check", type="primary"):
        number = save_log({"road": road, "zone": zone, "condition": condition, "when": when, "project": "TrafficPulse"})
        st.success(f"Saved as TP-{number:03d}.")
    if len(counts):
        by_zone = _counts(frame, "zone")
        ask_box([
            ("Which class has the most roads?", f"{counts.index[0]} with {int(counts.iloc[0])} roads. Source: highway in major_roads.csv."),
            ("Which area has the most mapped major roads?", f"{by_zone.index[0]} with {int(by_zone.iloc[0])}. Source: zone in major_roads.csv." if len(by_zone) else "No zone column."),
        ])


def transit_home(spec, frame):
    names = frame["stop_name"].astype(str) if "stop_name" in frame.columns else pd.Series(dtype=str)
    query = st.text_input("Find a stop", value="Huda")
    hits = frame[names.str.contains(query, case=False, na=False)].sort_values("trips", ascending=False) if "trips" in frame.columns else frame.iloc[0:0]
    if frame.empty or "trips" not in frame.columns:
        result_card("Decision", ["The stop file is not loaded."])
    else:
        top = frame.sort_values("trips", ascending=False).iloc[0]
        low = frame.sort_values("trips", ascending=True).iloc[0]
        result_card("Decision", [
            f"Most scheduled trips: {top['stop_name']} ({int(top['trips'])}).",
            f"Fewest scheduled trips: {low['stop_name']} ({int(low['trips'])}).",
            "These are timetable trips, not passengers. The trip model is no better than the average, so this count is the result.",
        ])
    if not hits.empty:
        st.dataframe(hits[["stop_name", "zone", "trips", "routes_serving"]].head(8), use_container_width=True, hide_index=True)
    stop = st.text_input("Stop you used", value=str(hits.iloc[0]["stop_name"]) if not hits.empty else "Huda City Centre")
    waited = st.number_input("Minutes you waited", min_value=0, value=8, step=1)
    ride = st.selectbox("Your ride", ["Got a seat", "Standing", "Bus was full"])
    result_card("Result for this entry", [f"{stop}: scheduled service is in the table above. You waited {int(waited)} minutes and recorded “{ride}”."])
    if st.button("Save this ride", type="primary"):
        number = save_log({"stop": stop, "minutes_waited": int(waited), "ride": ride, "project": "TransitWise"})
        st.success(f"Saved as TW-{number:03d}.")
    if "trips" in frame.columns and not frame.empty:
        low = frame.sort_values("trips", ascending=True).iloc[0]
        ask_box([
            ("Which stop has the fewest scheduled trips?", f"{low['stop_name']} in {low['zone']} with {int(low['trips'])} trips. Source: stops.csv."),
            ("How many stops are loaded?", f"{len(frame):,} stops. Source: stops.csv."),
        ])


def road_home(spec, frame):
    result_card("Decision", [
        "A photo is kept when it is sharp enough. The defect name is the one you choose.",
        "Sharpness is a measurement of the file. It is not a pothole detector.",
    ])
    photo = photo_check()
    place = st.text_input("Road or junction", value="Sohna Road junction")
    seen = st.selectbox("What you saw", ["pothole", "crack", "broken edge", "patch", "no defect visible", "not sure"])
    severity = st.selectbox("Your severity note", ["not graded", "low", "moderate", "high"])
    sharp = photo["sharp_enough"] if photo else "no photo"
    result_card("Result for this entry", [f"{place}: you marked {seen}, severity {severity}. Photo check: {sharp}."])
    if st.button("Save this road record", type="primary"):
        row = {"place": place, "defect": seen, "severity": severity, "project": "RoadCare AI"}
        if photo:
            row.update(photo)
        number = save_log(row)
        st.success(f"Saved as RC-{number:03d}.")
    log = read_log()
    if not log.empty and "defect" in log.columns:
        counts = log["defect"].value_counts()
        ask_box([("What has the class saved most?", f"{counts.index[0]} ({int(counts.iloc[0])} records). Source: class_log.csv.")])


def rain_home(spec, frame):
    work = frame.dropna(subset=["date"]) if "date" in frame.columns else frame
    if work.empty or "precipitation_sum" not in work.columns:
        result_card("Decision", ["The rainfall file is not loaded."])
        return
    days = sorted(work["date"].dropna().unique())
    last = work[work["date"] == days[-1]]
    prev = work[work["date"] == days[-2]] if len(days) > 1 else last
    last_mm = float(last["precipitation_sum"].mean())
    prev_mm = float(prev["precipitation_sum"].mean())
    result_card("Decision", [
        f"Latest loaded day averages {last_mm:.1f} mm, {rain_word(last_mm)}.",
        f"The figure used for the next day is yesterday's average, {prev_mm:.1f} mm, {rain_word(prev_mm)}. On the held-out test, yesterday's rain was closer than the random forest.",
        "Water on a road is recorded only when you save it.",
    ])
    means = work.groupby("zone")["precipitation_sum"].mean().sort_values(ascending=False)
    bar(spec, means.index, means.values, "Mean daily rain by area (mm)")
    area = zones(work)
    zone = st.selectbox("Area", area)
    held = st.selectbox("Did the road hold water?", ["No", "Yes"])
    zone_last = last.loc[last["zone"].astype(str) == zone, "precipitation_sum"]
    mm = float(zone_last.mean()) if len(zone_last) else last_mm
    result_card("Result for this entry", [
        f"{zone}: you marked “{held}”. Rain on the latest loaded day there is {mm:.1f} mm, {rain_word(mm)}.",
    ])
    if st.button("Save this note", type="primary"):
        number = save_log({"zone": zone, "road_held_water": held, "rain_mm": round(mm, 2), "project": "RainRoute"})
        st.success(f"Saved as RR-{number:03d}.")
    heavy = int(work["imd_category"].isin(["Heavy", "Very heavy", "Extremely heavy"]).sum()) if "imd_category" in work.columns else 0
    ask_box([
        ("Which area has the highest mean rain?", f"{means.index[0]} at {means.iloc[0]:.2f} mm a day. Source: daily_rainfall.csv."),
        ("How many zone-days are in a heavy band?", f"{heavy} zone-days. Source: imd_category in daily_rainfall.csv. This is a rainfall band, not a flood record."),
    ])


def jal_home(spec, frame):
    if frame.empty or "water_level_m" not in frame.columns:
        result_card("Decision", ["The well file is not loaded."])
        return
    latest = frame.sort_values("source_date").groupby("well_id", as_index=False).tail(1) if "source_date" in frame.columns else frame
    deepest = latest.sort_values("water_level_m", ascending=False).iloc[0]
    result_card("Decision", [
        f"Deepest latest reading: {deepest['well_id']} at {float(deepest['water_level_m']):.2f} m below ground, zone {deepest.get('zone', '')}.",
        "This is a groundwater level. Tap hours are a second number you enter. One does not stand in for the other.",
    ])
    means = latest.groupby("zone")["water_level_m"].mean().sort_values(ascending=False) if "zone" in latest.columns else pd.Series(dtype=float)
    if len(means):
        bar(spec, means.index, means.values, "Latest well depth by area (metres below ground)")
    wells = sorted(frame["well_id"].dropna().astype(str).unique().tolist())
    well = st.selectbox("Well", wells)
    history = frame[frame["well_id"].astype(str) == well]
    if "source_date" in history.columns:
        history = history.copy()
        history["_d"] = pd.to_datetime(history["source_date"], errors="coerce")
        history = history.sort_values("_d")
    previous = float(history.iloc[-1]["water_level_m"]) if len(history) else 0
    level = st.number_input("Level now (metres below ground)", min_value=0.0, value=float(round(previous, 2)), step=0.1)
    hours = st.number_input("Hours water came in the tap, if you timed it", min_value=0.0, value=0.0, step=0.5)
    change = level - previous
    word = "deeper than" if change > 0.05 else "shallower than" if change < -0.05 else "about the same as"
    result_card("Result for this entry", [
        f"{well}: {level:.2f} m is {word} the last loaded reading of {previous:.2f} m.",
        f"Tap hours entered: {hours:.1f}. That number is your timing, not the well depth.",
    ])
    if st.button("Save this reading", type="primary"):
        number = save_log({"well": well, "water_level_m": level, "tap_hours": hours, "compared_with_m": round(previous, 2), "project": "JalTrack"})
        st.success(f"Saved as JT-{number:03d}.")
    ask_box([
        ("Which well has the deepest latest reading?", f"{deepest['well_id']} at {float(deepest['water_level_m']):.2f} m. Source: the latest row for each well in gurugram_groundwater.csv."),
        ("How many wells are loaded?", f"{frame['well_id'].nunique()} wells and {len(frame):,} readings. Source: gurugram_groundwater.csv."),
    ])


def clean_home(spec, frame):
    counts = _counts(frame, "zone")
    fewest = f"Fewest mapped facilities: {counts.index[-1]} ({int(counts.iloc[-1])})." if len(counts) else "No facilities loaded."
    result_card("Decision", [fewest, "A missing bin on the map is not proof the street has no bin. An overflow is recorded when you save it."])
    if len(counts):
        bar(spec, counts.index, counts.values, "Mapped waste facilities by area")
    area = zones(frame) or ["Central Gurugram"]
    place = st.text_input("Place", value="Sector 46 market")
    zone = st.selectbox("Area", area)
    kind = st.selectbox("What you saw", ["overflowing bin", "garbage heap", "drain blocked with waste", "bin missing", "cleared"])
    status = st.selectbox("Status in this class log", ["noted", "being discussed", "closed in this log"])
    result_card("Result for this entry", [f"{place} ({zone}): {kind}. Status {status}."])
    if st.button("Save this spot", type="primary"):
        number = save_log({"place": place, "zone": zone, "what": kind, "status": status, "project": "CleanGurugram"})
        st.success(f"Saved as CG-{number:03d}.")
    if len(counts):
        ask_box([("Which area has the fewest mapped facilities?", f"{counts.index[-1]} with {int(counts.iloc[-1])}. Source: waste_facilities.csv.")])


def green_home(spec, frame):
    if frame.empty or "area_m2" not in frame.columns:
        result_card("Decision", ["The green-space file is not loaded."])
        return
    totals = frame.groupby("zone")["area_m2"].sum().sort_values(ascending=False)
    hectares = totals.iloc[0] / 10000
    result_card("Decision", [
        f"Largest mapped green area: {totals.index[0]} ({hectares:.1f} hectares).",
        "The sum is of OpenStreetMap polygons near that sampling point. It is not a satellite green-cover percentage.",
    ])
    bar(spec, totals.index, (totals / 10000).round(2).values, "Mapped green area by zone (hectares)")
    area = zones(frame)
    place = st.text_input("Place you visited", value="Leisure Valley")
    zone = st.selectbox("Area", area)
    part = st.selectbox("When", ["Morning", "Evening"])
    usable = st.selectbox("Could you use it?", ["Yes", "Partly", "No"])
    result_card("Result for this entry", [f"{place}, {part}: {usable}. The map area for {zone} is {totals.get(zone, 0)/10000:.1f} hectares."])
    if st.button("Save this visit", type="primary"):
        number = save_log({"place": place, "zone": zone, "when": part, "usable": usable, "project": "GreenMap AI"})
        st.success(f"Saved as GM-{number:03d}.")
    ask_box([("Which area has the most mapped green space?", f"{totals.index[0]} with {hectares:.1f} hectares. Source: area_m2 in green_spaces.csv.")])


def class_home(spec, frame):
    result_card("Decision", [
        "Enter the classroom meter reading. The comparison uses readings saved for that room.",
        "The Reference data menu is one house in Stambruges, Belgium. It is the method file, not the school meter.",
    ])
    room = st.text_input("Classroom", value="XII A")
    reading = st.number_input("Meter reading this hour (watt-hours)", min_value=0.0, value=120.0, step=1.0)
    appliances = st.multiselect("What was on", ["Fans", "Lights", "AC", "Projector"], default=["Fans", "Lights"])
    log = read_log()
    room_rows = log[log["room"].astype(str) == room] if not log.empty and "room" in log.columns else pd.DataFrame()
    if len(room_rows) and "watt_hours" in room_rows.columns:
        usual = float(pd.to_numeric(room_rows["watt_hours"], errors="coerce").mean())
        compare = f"The saved average for {room} is {usual:.0f} Wh. This reading is {reading - usual:+.0f} Wh against that average."
    else:
        compare = f"This is the first saved reading for {room}."
    result_card("Result for this entry", [f"{room}: {reading:.0f} Wh. On: {', '.join(appliances) or 'nothing ticked'}.", compare])
    if st.button("Save this reading", type="primary"):
        number = save_log({"room": room, "watt_hours": reading, "on": ", ".join(appliances), "project": "ClassSense"})
        st.success(f"Saved as CS-{number:03d}.")
    if not frame.empty and "Appliances" in frame.columns:
        ask_box([("What is in the reference file?", f"Mean appliance load {frame['Appliances'].mean():.0f} Wh per hour in one Belgian house. Source: reference_hourly_energy.csv. Do not quote this as the school.")])


def food_home(spec, frame):
    result_card("Decision", ["Waste percent is leftover divided by prepared. Over 20 percent, prepare less of that dish next time."])
    item = st.text_input("Dish", value="Rajma rice")
    meal = st.selectbox("Meal", ["breakfast", "lunch", "snack"], index=1)
    prepared = st.number_input("Prepared (kg)", min_value=0.0, value=12.0, step=0.1)
    leftover = st.number_input("Leftover (kg)", min_value=0.0, value=3.5, step=0.1)
    students = st.number_input("Students counted", min_value=0, value=180, step=1)
    price = st.number_input("Price per kg (rupees)", min_value=0.0, value=80.0, step=1.0)
    percent = (leftover / prepared * 100) if prepared else 0
    rupees = leftover * price
    each = (leftover / students) if students else 0
    advice = "Prepare less of this dish next time." if percent > 20 else "Waste is within 20 percent."
    result_card("Result for this entry", [
        f"{meal.title()}, {item}: {percent:.0f}% left over, about Rs {rupees:.0f}, {each*1000:.0f} g per student.",
        advice,
    ])
    if st.button("Save this meal", type="primary"):
        number = save_log({
            "meal": meal, "item": item, "prepared_kg": prepared, "leftover_kg": leftover,
            "students": int(students), "price_per_kg": price, "waste_percent": round(percent, 1),
            "rupees_wasted": round(rupees, 1), "project": "FoodWise",
        })
        st.success(f"Saved as FW-{number:03d}.")
    log = read_log()
    if not log.empty and "waste_percent" in log.columns:
        worst = log.sort_values("waste_percent", ascending=False).iloc[0]
        grouped = log.groupby("item")["leftover_kg"].sum().sort_values(ascending=False)
        bar(spec, grouped.index, grouped.values, "Leftover kilograms saved by dish")
        ask_box([("Which saved dish wasted the most?", f"{worst['item']} at {worst['waste_percent']}% . Source: class_log.csv.")])


def library_home(spec, frame):
    result_card("Decision", [
        "Type a title or a subject. Five works with a similar subject are listed.",
        "A shared subject is not a promise that a student will like the book. School copies are marked only when you save them.",
    ])
    query = st.text_input("Title or subject", value="climate")
    rows = _similar(query, frame)
    if rows is None:
        st.caption("The recommender file is not loaded. The table below is a title search of the catalogue.")
        if not frame.empty and "title" in frame.columns:
            mask = frame["title"].astype(str).str.contains(query, case=False, na=False) | frame["subjects"].astype(str).str.contains(query, case=False, na=False)
            st.dataframe(frame.loc[mask, [c for c in ["title", "authors", "subjects"] if c in frame.columns]].head(5), use_container_width=True, hide_index=True)
    else:
        st.dataframe(rows, use_container_width=True, hide_index=True)
    title = st.text_input("Mark a title", value=query)
    have = st.selectbox("Does the school library have a copy?", ["Not checked", "Yes", "No"])
    result_card("Result for this entry", [f"“{title}” marked {have}. This mark is the class record, not the Open Library record."])
    if st.button("Save this mark", type="primary"):
        number = save_log({"title": title, "school_copy": have, "project": "LibraryLens"})
        st.success(f"Saved as LL-{number:03d}.")
    if not frame.empty and "subjects" in frame.columns:
        first = frame["subjects"].astype(str).str.split(";").str[0].str.strip()
        top = first[first.str.len() > 0].value_counts()
        if len(top):
            ask_box([("What subject appears most in the catalogue?", f"{top.index[0]} ({int(top.iloc[0])} works). Source: the first subject in catalogue.csv.")])


def _similar(query: str, frame: pd.DataFrame):
    path = _root() / "models" / "recommender.joblib"
    if not path.exists() or not query.strip():
        return None
    import joblib
    from sklearn.metrics.pairwise import cosine_similarity
    try:
        bundle = joblib.load(path)
    except Exception:
        return None
    vector = bundle["vectorizer"]
    train = bundle["train_index"].fillna("")
    matrix = vector.transform((train["title"] + " " + train["subjects"]).str.lower())
    scores = cosine_similarity(vector.transform([query.lower()]), matrix).ravel()
    order = scores.argsort()[::-1][:5]
    rows = train.iloc[order][["title", "authors", "subjects"]].copy()
    rows.insert(0, "similarity", scores[order].round(3))
    return rows


def aqua_home(spec, frame):
    result_card("Decision", ["Pass means TDS is within the limit you set and smell and colour are fine. Otherwise the tap is marked retest."])
    tap = st.text_input("Tap or cooler", value="XII B corridor cooler")
    tds = st.number_input("TDS (mg/L)", min_value=0.0, value=320.0, step=10.0)
    limit = st.number_input("TDS limit (mg/L)", min_value=1.0, value=500.0, step=10.0)
    smell = st.selectbox("Smell", ["Fine", "Not fine"])
    colour = st.selectbox("Colour", ["Clear", "Not clear"])
    reasons = []
    if tds > limit:
        reasons.append(f"TDS {tds:.0f} is over the limit of {limit:.0f}")
    if smell != "Fine":
        reasons.append("smell is not fine")
    if colour != "Clear":
        reasons.append("colour is not clear")
    verdict = "Retest" if reasons else "Pass"
    detail = "; ".join(reasons) if reasons else "TDS, smell and colour are within the checks on this form."
    result_card("Result for this entry", [f"{tap}: {verdict}. {detail}"])
    if st.button("Save this check", type="primary"):
        number = save_log({"tap": tap, "tds": tds, "limit": limit, "smell": smell, "colour": colour, "verdict": verdict, "project": "AquaClass"})
        st.success(f"Saved as AC-{number:03d}.")
    log = read_log()
    if not log.empty and "verdict" in log.columns:
        failed = log[log["verdict"] == "Retest"]
        ask_box([("Which saved taps need a retest?", ", ".join(failed["tap"].astype(str).unique()) if len(failed) else "None of the saved checks failed. Source: class_log.csv.")])


def bin_home(spec, frame):
    result_card("Decision", ["Pick the item. The bin and the reason come from the school list on this page."])
    item = st.selectbox("Item", list(BINS))
    bin_name, reason = BINS[item]
    result_card("Result", [f"{item} goes in {bin_name}. {reason}"])
    if st.button("Save this sort", type="primary"):
        number = save_log({"item": item, "bin": bin_name, "reason": reason, "project": "BinSmart"})
        st.success(f"Saved as BS-{number:03d}.")
    st.markdown("**One-question quiz**")
    if "quiz_item" not in st.session_state:
        st.session_state.quiz_item = "Plastic bottle"
    quiz_item = st.session_state.quiz_item
    guess = st.selectbox("Where does this go? " + quiz_item, ["Wet waste", "Dry waste", "Recyclable", "Keep separate"])
    if st.button("Check the quiz"):
        answer, why = BINS[quiz_item]
        if guess == answer:
            st.success(f"Yes. {why}")
        else:
            st.warning(f"The list says {answer}. {why}")
        others = [name for name in BINS if name != quiz_item]
        st.session_state.quiz_item = others[hash(quiz_item) % len(others)]
    log = read_log()
    if not log.empty and "bin" in log.columns:
        counts = log["bin"].value_counts()
        ask_box([("Which bin has the class used most?", f"{counts.index[0]} ({int(counts.iloc[0])} saves). Source: class_log.csv.")])


def plant_home(spec, frame):
    result_card("Decision", [
        "The photo check says whether the picture is sharp enough to keep.",
        "The plant name, the place, and the next check date are what you type. This page does not name a disease.",
    ])
    photo = photo_check()
    name = st.text_input("Plant", value="Money plant")
    place = st.text_input("Where it is", value="Biology lab window")
    watered = st.date_input("Last watered", value=date.today())
    nxt = st.date_input("Next check", value=date.today())
    note = st.text_input("Note", value="Leaves look dry at the tips")
    sharp = photo["sharp_enough"] if photo else "no photo"
    due = "Due for a check today." if nxt <= date.today() else f"Next check {nxt.isoformat()}."
    result_card("Result for this entry", [f"{name} at {place}. Photo: {sharp}. {due} Note: {note}"])
    if st.button("Save this plant", type="primary"):
        row = {"plant": name, "place": place, "last_watered": watered.isoformat(), "next_check": nxt.isoformat(), "note": note, "project": "PlantPal"}
        if photo:
            row.update(photo)
        number = save_log(row)
        st.success(f"Saved as PP-{number:03d}.")
    log = read_log()
    if not log.empty and "next_check" in log.columns:
        due_rows = log[pd.to_datetime(log["next_check"], errors="coerce").dt.date <= date.today()]
        names = ", ".join(due_rows["plant"].astype(str).unique()) if len(due_rows) else "None"
        ask_box([("Which saved plants are due for a check?", f"{names}. Source: next_check in class_log.csv.")])


def dust_home(spec, frame):
    counts = _counts(frame, "zone")
    result_card("Decision", [
        f"Most mapped construction features: {counts.index[0]} ({int(counts.iloc[0])})." if len(counts) else "No construction file loaded.",
        "This count is not a dust reading. Low, moderate or high is the note you save.",
    ])
    if len(counts):
        bar(spec, counts.index, counts.values, "Mapped construction features by area")
    area = zones(frame) or ["Central Gurugram"]
    site = st.text_input("Site", value="Construction beside the main road")
    zone = st.selectbox("Area", area)
    level = st.selectbox("Dust note", ["Low", "Moderate", "High"])
    action = "Stay back from the site and note the time." if level == "High" else "Keep the note with the place."
    result_card("Result for this entry", [f"{site} ({zone}): {level}. {action}"])
    if st.button("Save this note", type="primary"):
        number = save_log({"site": site, "zone": zone, "dust_note": level, "project": "DustWatch"})
        st.success(f"Saved as DW-{number:03d}.")
    if len(counts):
        ask_box([("Which area has the most mapped construction?", f"{counts.index[0]} with {int(counts.iloc[0])} features. Source: construction_sites.csv. This is not a PM10 reading.")])


def shop_home(spec, frame):
    result_card("Decision", [
        "Order quantity uses your reorder point and what is left on the shelf.",
        "The UK 2010–2011 forecast is on the Model page. It was worse than the average, so it is not used for this order.",
    ])
    item = st.text_input("Item", value="Notebook")
    sold = st.number_input("Sold this week", min_value=0, value=24, step=1)
    left = st.number_input("Left on the shelf", min_value=0, value=10, step=1)
    point = st.number_input("Reorder when left is below", min_value=0, value=20, step=1)
    order = max(0, int(point - left))
    line = f"Order {order}." if order else "No order this week. Stock is at or above the reorder point."
    result_card("Result for this entry", [f"{item}: sold {int(sold)}, left {int(left)}, reorder point {int(point)}. {line}"])
    if st.button("Save this stock row", type="primary"):
        number = save_log({"item": item, "sold": int(sold), "left": int(left), "reorder_point": int(point), "order": order, "project": "ShopSmart"})
        st.success(f"Saved as SS-{number:03d}.")
    log = read_log()
    if not log.empty and "order" in log.columns:
        need = log[pd.to_numeric(log["order"], errors="coerce") > 0]
        ask_box([("Which saved items need an order?", ", ".join(need["item"].astype(str)) if len(need) else "None. Source: class_log.csv.")])


def park_home(spec, frame):
    if frame.empty or "area_m2" not in frame.columns:
        result_card("Decision", ["The park file is not loaded."])
        return
    areas = pd.to_numeric(frame["area_m2"], errors="coerce")
    sized = frame.loc[areas.notna()].copy()
    if sized.empty:
        result_card("Decision", [
            f"{len(frame):,} parks are on the map. Area is missing for these rows, so the largest park cannot be calculated.",
            "A visit exists when you save one.",
        ])
    else:
        biggest = sized.loc[pd.to_numeric(sized["area_m2"], errors="coerce").idxmax()]
        label = biggest["name"] if "name" in sized.columns and pd.notna(biggest.get("name")) else "an unnamed polygon"
        result_card("Decision", [
            f"Largest mapped park or garden: {label} ({float(biggest['area_m2'])/10000:.2f} hectares), area {biggest.get('zone', '')}.",
            "Visitor counts are not in the map. A visit exists when you save one.",
        ])
    named = frame[frame["name"].notna()]["name"].astype(str).head(40).tolist() if "name" in frame.columns else []
    options = named or ["Unnamed park"]
    park = st.selectbox("Park", options)
    part = st.selectbox("When you went", ["Morning", "Evening"])
    result_card("Result for this entry", [f"Visit saved for {park}, {part}. The size on the map and the visit are kept as separate facts."])
    if st.button("Save this visit", type="primary"):
        number = save_log({"park": park, "when": part, "project": "ParkPulse"})
        st.success(f"Saved as PK-{number:03d}.")
    log = read_log()
    unnamed = int(frame["name"].isna().sum()) if "name" in frame.columns else 0
    questions = [("How many mapped parks have no name?", f"{unnamed} of {len(frame)}. Source: parks.csv.")]
    if not log.empty and "when" in log.columns:
        counts = log["when"].value_counts()
        questions.insert(0, ("Are the saved visits mostly morning or evening?", f"{counts.index[0]} ({int(counts.iloc[0])} of {len(log)}). Source: class_log.csv."))
    ask_box(questions)


def civic_home(spec, frame):
    result_card("Decision", [
        "Choose a category or let the word list suggest one. Matching words are shown.",
        "Saving here creates a school log number. It does not file the complaint with MCG or GMDA.",
    ])
    text = st.text_area("What happened", value="There is a big garbage heap near the park gate on Golf Course Road.")
    found = []
    lowered = text.lower()
    for category, words in CIVIC_RULES:
        hits = [word for word in words if word in lowered]
        if hits:
            found.append((category, hits))
    found.sort(key=lambda item: len(item[1]), reverse=True)
    suggested = found[0][0] if found else "other"
    options = ["waste", "water", "road", "drainage", "streetlight", "park", "other"]
    chosen = st.selectbox("Category you choose", options, index=options.index(suggested) if suggested in options else 0)
    place = st.text_input("Place", value="Park gate, Golf Course Road")
    status = st.selectbox("Status in this class log", ["noted", "being discussed", "closed in this log"])
    match_line = "No listed word matched." if not found else "Words matched: " + "; ".join(f"{name}: {', '.join(words)}" for name, words in found)
    agree = "The word list and your choice are the same." if chosen == suggested else f"The word list suggests {suggested}. You chose {chosen}. Both are saved."
    log = read_log()
    duplicate = ""
    if not log.empty and {"place", "category"}.issubset(log.columns):
        same = log[(log["place"].astype(str).str.lower() == place.lower()) & (log["category"].astype(str) == chosen)]
        if len(same):
            duplicate = f" This place and category were already saved {len(same)} time(s)."
    result_card("Result for this entry", [match_line, agree + duplicate, f"Status will be {status}."])
    if st.button("Save this complaint", type="primary"):
        number = save_log({"place": place, "text": text, "suggested": suggested, "category": chosen, "status": status, "project": "CivicVoice"})
        st.success(f"Saved as CV-{number:03d}. This number is for the class log.")
    ask_box([
        ("What category does the example sentence suggest?", f"The sentence in the box suggests {suggested}. {match_line}"),
        ("How many complaints are saved?", f"{len(log)} saved. Source: class_log.csv." if not log.empty else "None yet. Source: class_log.csv."),
    ])
