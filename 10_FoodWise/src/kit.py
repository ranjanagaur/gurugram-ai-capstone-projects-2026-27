"""Shared dashboard kit copied into each project so the app can run on its own."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]


def project_root() -> Path:
    return ROOT


def read_csv(relative: str) -> pd.DataFrame:
    path = ROOT / relative
    if not path.exists() or path.stat().st_size < 10:
        return pd.DataFrame()
    frame = pd.read_csv(path)
    for column in frame.columns:
        if column in {"date", "week", "when", "InvoiceDate"} or column.endswith("_date"):
            frame[column] = pd.to_datetime(frame[column], errors="coerce")
    return frame


def read_metrics() -> dict:
    path = ROOT / "models" / "metrics.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def boot(spec: dict) -> None:
    st.set_page_config(
        page_title=spec["title"],
        page_icon=spec.get("icon", "●"),
        layout="wide",
        initial_sidebar_state="expanded",
    )
    colors = spec["colors"]
    st.markdown(
        f"""
        <style>
        .stApp {{ background: {colors['bg']}; color: {colors['ink']}; }}
        h1, h2, h3 {{ letter-spacing: -0.03em; }}
        .hero {{
            background: {colors['panel']};
            border: 1px solid {colors['line']};
            border-radius: 18px;
            padding: 22px 26px 18px 26px;
            margin-bottom: 16px;
        }}
        .mark {{
            display: inline-flex; align-items: center; justify-content: center;
            width: 42px; height: 42px; border-radius: 12px;
            background: {colors['accent']}; color: {colors['on_accent']};
            font-weight: 700; margin-right: 12px;
        }}
        .kicker {{ color: {colors['accent']}; font-size: 0.78rem; letter-spacing: 0.14em; text-transform: uppercase; margin: 0; }}
        .subtitle {{ color: {colors['muted']}; margin-top: 6px; }}
        .banner {{
            background: {colors['panel']};
            border-left: 4px solid {colors['warn']};
            padding: 10px 14px; border-radius: 10px; margin: 8px 0 14px 0;
            color: {colors['ink']};
        }}
        div[data-testid="stMetric"] {{
            background: {colors['panel']};
            border: 1px solid {colors['line']};
            border-radius: 14px; padding: 8px 12px;
        }}
        .result {{
            background: {colors['panel']};
            border: 1px solid {colors['line']};
            border-left: 4px solid {colors['accent']};
            border-radius: 14px;
            padding: 14px 16px;
            margin: 8px 0 14px 0;
        }}
        [data-testid="stToolbar"] {{visibility: hidden; height: 0;}}
        #MainMenu {{visibility: hidden;}}
        footer {{visibility: hidden;}}
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        f"""
        <div class="hero">
          <p class="kicker">{spec['kicker']}</p>
          <div style="display:flex;align-items:center;margin-top:8px;">
            <div class="mark">{spec['mark']}</div>
            <div>
              <h1 style="margin:0;font-size:1.8rem;">{spec['title']}</h1>
              <div class="subtitle">{spec['tagline']}</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if spec.get("banner"):
        st.markdown(f'<div class="banner">{spec["banner"]}</div>', unsafe_allow_html=True)
    st.sidebar.markdown(f"**{spec['title']}**")
    st.sidebar.caption(spec.get("sidebar_note", "Delhi Public School Sushant Lok · Gurugram · 2026–27"))
    updated = data_timestamp(spec)
    if updated:
        st.sidebar.caption(f"Data file updated {updated}")


def data_timestamp(spec: dict) -> str | None:
    relative = spec.get("primary_file")
    if not relative:
        return None
    path = ROOT / relative
    if not path.exists():
        return None
    return datetime.fromtimestamp(path.stat().st_mtime).strftime("%d %b %Y, %H:%M")


def require_frame(frame: pd.DataFrame, message: str) -> bool:
    if frame.empty:
        st.info(message)
        return False
    return True


def filter_frame(spec: dict, frame: pd.DataFrame) -> pd.DataFrame:
    if frame.empty:
        return frame
    work = frame.copy()
    zone_col = spec.get("zone_col")
    if zone_col and zone_col in work.columns:
        choices = ["All areas"] + sorted(work[zone_col].dropna().astype(str).unique().tolist())
        picked = st.sidebar.selectbox("Area", choices)
        if picked != "All areas":
            work = work[work[zone_col].astype(str) == picked]
    date_col = spec.get("date_col")
    if date_col and date_col in work.columns and work[date_col].notna().any():
        start = work[date_col].min().date()
        end = work[date_col].max().date()
        picked = st.sidebar.date_input("Date range", value=(start, end), min_value=start, max_value=end)
        if isinstance(picked, tuple) and len(picked) == 2:
            work = work[(work[date_col].dt.date >= picked[0]) & (work[date_col].dt.date <= picked[1])]
        elif picked:
            work = work[work[date_col].dt.date == picked]
    search_col = spec.get("search_cols") or []
    query = st.sidebar.text_input("Search")
    if query and search_col:
        mask = False
        for column in search_col:
            if column in work.columns:
                mask = mask | work[column].astype(str).str.contains(query, case=False, na=False)
        work = work[mask]
    return work


def kpis(items: list[tuple[str, str]]) -> None:
    if not items:
        return
    columns = st.columns(len(items))
    for column, (label, value) in zip(columns, items):
        column.metric(label, value)


def charts(spec: dict, frame: pd.DataFrame) -> None:
    colors = spec["colors"]
    for chart in spec.get("charts", []):
        kind = chart["type"]
        if kind == "bar_count":
            needed = [chart["x"]]
        elif kind == "hist":
            needed = [chart["y"]]
        else:
            needed = [chart.get("x"), chart["y"]]
        if any(column not in frame.columns for column in needed):
            continue
        work = frame.dropna(subset=needed)
        if work.empty:
            continue
        title = chart["title"]
        color = chart.get("color")
        if kind == "line" and color and color in work.columns and work[color].nunique() > 5:
            work = work.groupby(chart["x"], as_index=False)[chart["y"]].mean()
            title = title + " — average of the areas in this filter"
            color = None
        if kind == "line":
            figure = px.line(work, x=chart["x"], y=chart["y"], color=color, title=title) if color else px.line(work, x=chart["x"], y=chart["y"], title=title)
        elif kind == "bar_mean":
            grouped = work.groupby(chart["x"], as_index=False)[chart["y"]].mean()
            figure = px.bar(grouped, x=chart["x"], y=chart["y"], title=title)
        elif kind == "bar_count":
            counts = work[chart["x"]].astype(str).value_counts().reset_index()
            counts.columns = [chart["x"], "records"]
            figure = px.bar(counts, x=chart["x"], y="records", title=title)
        elif kind == "scatter":
            figure = px.scatter(work, x=chart["x"], y=chart["y"], color=chart.get("color"), opacity=0.65, title=title)
        elif kind == "hist":
            figure = px.histogram(work, x=chart["y"], color=chart.get("color"), title=title)
        else:
            continue
        figure.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color=colors["ink"],
            margin=dict(l=10, r=10, t=48, b=10),
            legend_title_text="",
        )
        st.plotly_chart(figure, use_container_width=True)


def show_table(frame: pd.DataFrame, limit: int = 500) -> None:
    if frame.empty:
        st.info("No rows to show.")
        return
    st.dataframe(frame.head(limit), use_container_width=True, hide_index=True)
    st.download_button(
        "Download this table as CSV",
        data=frame.to_csv(index=False).encode("utf-8"),
        file_name="filtered_export.csv",
        mime="text/csv",
    )
    st.caption(f"Showing {min(limit, len(frame))} of {len(frame)} filtered rows.")


def map_panel(spec: dict, frame: pd.DataFrame) -> None:
    lat, lon = spec.get("lat_col", "latitude"), spec.get("lon_col", "longitude")
    if frame.empty or lat not in frame.columns or lon not in frame.columns:
        st.info("No coordinates are available for a map.")
        return
    points = frame.dropna(subset=[lat, lon]).copy()
    if points.empty:
        st.info("No coordinates are available for a map.")
        return
    import folium
    from folium.plugins import MarkerCluster
    from streamlit_folium import st_folium

    center = [points[lat].mean(), points[lon].mean()]
    canvas = folium.Map(location=center, zoom_start=11, tiles="CartoDB positron")
    value_col = spec.get("map_value")
    cluster = MarkerCluster(name="Records")
    for row in points.head(1200).itertuples(index=False):
        record = row._asdict()
        value = record.get(value_col) if value_col else None
        label_bits = []
        for column in spec.get("popup_cols", []):
            if column in record and pd.notna(record[column]):
                label_bits.append(f"<b>{column}</b>: {record[column]}")
        if value_col and pd.notna(value):
            label_bits.insert(0, f"<b>{value_col}</b>: {value}")
        folium.CircleMarker(
            location=[record[lat], record[lon]],
            radius=6,
            color=spec["colors"]["accent"],
            fill=True,
            fill_opacity=0.75,
            popup=folium.Popup("<br>".join(label_bits) or spec["title"], max_width=280),
        ).add_to(cluster)
    cluster.add_to(canvas)
    folium.LayerControl().add_to(canvas)
    st_folium(canvas, height=520, use_container_width=True)
    if len(points) > 1200:
        st.caption("The map shows the first 1,200 points so the page stays responsive. The table and export include the full filter.")
    missing_zones = []
    zone_file = ROOT / "data" / "processed" / "sampling_zones.csv"
    zone_col = spec.get("zone_col")
    if zone_file.exists() and zone_col and zone_col in points.columns:
        expected = set(pd.read_csv(zone_file)["zone"])
        present = set(points[zone_col].dropna().astype(str))
        missing_zones = sorted(expected - present)
    if missing_zones:
        st.warning("Sampling zones with no mapped records in the current filter: " + ", ".join(missing_zones))
    else:
        st.caption("Coverage is calculated from the records on this map. A marker does not mean the whole sector was surveyed.")


def quality_page(spec: dict, frame: pd.DataFrame) -> None:
    st.subheader("Data quality")
    if frame.empty:
        st.info("The main data file is not available, so quality statistics cannot be calculated.")
        return
    rows = {
        "Rows in the current filter": len(frame),
        "Columns": len(frame.columns),
    }
    if spec.get("date_col") in frame.columns and frame[spec["date_col"]].notna().any():
        rows["Earliest date"] = str(frame[spec["date_col"]].min().date())
        rows["Latest date"] = str(frame[spec["date_col"]].max().date())
    if spec.get("zone_col") in frame.columns:
        rows["Sampling zones present"] = int(frame[spec["zone_col"]].nunique())
    if spec.get("lat_col", "latitude") in frame.columns:
        rows["Rows with coordinates"] = int(frame[[spec.get("lat_col", "latitude"), spec.get("lon_col", "longitude")]].dropna().shape[0])
    duplicate_subset = [column for column in frame.columns if column not in {"subindices_json", "co_unit_note"}]
    rows["Duplicate rows"] = int(frame.duplicated(subset=duplicate_subset).sum())
    if "data_origin" in frame.columns:
        rows["Data origins"] = ", ".join(sorted(frame["data_origin"].astype(str).unique()))
    kpis([(key, str(value)) for key, value in list(rows.items())[:4]])
    missing = frame.isna().mean().sort_values(ascending=False).head(12).mul(100).round(1)
    missing = missing[missing > 0]
    if missing.empty:
        st.success("No missing values in the displayed columns.")
    else:
        st.markdown("**Largest gaps (percent missing)**")
        st.dataframe(missing.rename("percent_missing"), use_container_width=True)
    metrics = read_metrics()
    if metrics:
        st.markdown("**Model split sizes recorded at training**")
        st.write(
            {
                "Training rows": metrics.get("train_rows"),
                "Validation rows": metrics.get("validation_rows"),
                "Test rows": metrics.get("test_rows"),
                "Split": metrics.get("split"),
            }
        )
    st.markdown(spec.get("quality_note", ""))


def model_page(spec: dict) -> None:
    st.subheader("Model performance")
    metrics = read_metrics()
    if not metrics or metrics.get("trained") is False:
        st.info(spec.get("no_model_message", "A predictive model was not trained because the required observations are not available yet."))
        if metrics.get("reason"):
            st.write(metrics["reason"])
        return
    columns = st.columns(3)
    columns[0].metric("Selected model", str(metrics.get("selected_model") or metrics.get("algorithm")))
    if "test_mae" in metrics:
        columns[1].metric("Test MAE", f"{metrics['test_mae']:.3f}")
        columns[2].metric("Test R²", f"{metrics['test_r2']:.3f}")
    elif "precision_at_5_same_first_subject" in metrics:
        precision = metrics["precision_at_5_same_first_subject"]
        columns[1].metric("Precision at 5", "n/a" if precision is None else f"{precision:.3f}")
        columns[2].metric("Test works", str(metrics.get("test_rows")))
    st.markdown("**How the model was chosen**")
    st.write(metrics.get("selection_rule") or metrics.get("split"))
    if metrics.get("validation_comparison"):
        comparison = pd.DataFrame(metrics["validation_comparison"])
        st.plotly_chart(px.bar(comparison, x="model", y="val_mae", title="Validation mean absolute error (lower is better)"), use_container_width=True)
        st.dataframe(comparison, use_container_width=True, hide_index=True)
    if "baseline_test_mae" in metrics:
        st.markdown(
            f"Historical-mean baseline on the same test rows: MAE {metrics['baseline_test_mae']:.3f}, "
            f"RMSE {metrics['baseline_test_rmse']:.3f}, R² {metrics['baseline_test_r2']:.3f}."
        )
    if "persistence_test_mae" in metrics:
        st.markdown(f"Persistence baseline (tomorrow equals today) test MAE: {metrics['persistence_test_mae']:.3f}.")
    if metrics.get("interpretation"):
        st.info(metrics["interpretation"])
    if metrics.get("limitation"):
        st.warning(metrics["limitation"])
    examples = list((ROOT / "outputs" / "predictions").glob("*.csv"))
    if examples:
        st.markdown("**Example predictions from the held-out test set**")
        st.dataframe(pd.read_csv(examples[0]).head(12), use_container_width=True, hide_index=True)


def predict_page(spec: dict, frame: pd.DataFrame) -> None:
    st.subheader(spec.get("predict_title", "Prediction"))
    metrics = read_metrics()
    model_file = ROOT / spec.get("model_file", "models/model.joblib")
    if not metrics or not model_file.exists() or metrics.get("trained") is False:
        st.info(spec.get("no_model_message", "Prediction is unavailable until a model has been trained on sufficient data."))
        return
    st.caption(metrics.get("task", ""))
    features = metrics.get("features") or []
    if not features:
        st.info("The saved metrics do not list model features.")
        return
    import joblib

    model = joblib.load(model_file)
    values = {}
    columns = st.columns(2)
    for index, feature in enumerate(features):
        with columns[index % 2]:
            if feature == spec.get("zone_col") and feature in frame.columns:
                options = sorted(frame[feature].dropna().astype(str).unique().tolist())
                values[feature] = st.selectbox(feature, options)
            elif feature in frame.columns and pd.api.types.is_numeric_dtype(frame[feature]):
                default = float(frame[feature].median())
                values[feature] = st.number_input(feature, value=default, format="%.4f")
            else:
                values[feature] = st.text_input(feature, value="")
    if st.button("Run prediction", type="primary"):
        row = pd.DataFrame([values])
        for feature in features:
            if feature in frame.columns and pd.api.types.is_numeric_dtype(frame[feature]):
                row[feature] = pd.to_numeric(row[feature], errors="coerce")
        try:
            prediction = model.predict(row)[0]
        except Exception as exc:
            st.error(f"The model could not score this input. {exc}")
            return
        st.metric(spec.get("predict_label", "Prediction"), f"{float(prediction):.3f}")
        st.caption("This is the model's output for the entered values. It is not an official forecast.")
        if metrics.get("interpretation"):
            st.info(metrics["interpretation"])
        if metrics.get("limitation"):
            st.warning(metrics["limitation"])


def insights_page(lines: list[str]) -> None:
    st.subheader("Insights calculated from this data")
    if not lines:
        st.info("Not enough data to calculate insights.")
        return
    for line in lines:
        st.markdown(f"- {line}")
    st.caption("These statements are descriptive calculations from the loaded file. They are separate from model predictions.")


def about_page(spec: dict) -> None:
    st.subheader("About this project")
    for section in spec.get("about", []):
        st.markdown(f"### {section['heading']}")
        st.markdown(section["body"])
    st.markdown("### Group")
    for student in spec.get("students", []):
        st.markdown(f"- {student}")
    st.caption("Mentor: Ms. Ranjana Gaur · Delhi Public School Sushant Lok, Gurugram · Academic session 2026–27")


def collect_page(spec: dict) -> None:
    st.subheader("Add an observation")
    st.markdown(spec.get("collect_help", "Save only what you observed. Leave a location blank if you have not verified the coordinates."))
    fields = spec.get("form_fields", [])
    if not fields:
        st.info("This project does not take manual observations.")
        return
    entered = {}
    for field in fields:
        kind = field["kind"]
        label = field["label"]
        key = field["name"]
        if kind == "date":
            entered[key] = st.date_input(label).isoformat()
        elif kind == "number":
            entered[key] = st.number_input(label, value=0.0)
        elif kind == "select":
            entered[key] = st.selectbox(label, field["options"])
        else:
            entered[key] = st.text_input(label)
    if st.button("Save observation"):
        path = ROOT / "data" / "collected" / "observations.csv"
        path.parent.mkdir(parents=True, exist_ok=True)
        entered["data_origin"] = "student_observation"
        if path.exists() and path.stat().st_size > 0:
            existing = pd.read_csv(path)
            updated = pd.concat([existing, pd.DataFrame([entered])], ignore_index=True)
        else:
            updated = pd.DataFrame([entered])
        updated.to_csv(path, index=False)
        st.success("Saved in data/collected/observations.csv with data_origin = student_observation.")
    collected = ROOT / "data" / "collected" / "observations.csv"
    if collected.exists():
        frame = pd.read_csv(collected)
        st.markdown("**Observations saved on this computer**")
        show_table(frame)
        if len(frame):
            st.download_button("Download observations", frame.to_csv(index=False).encode("utf-8"), "observations.csv", "text/csv")


def report_page(spec: dict, frame: pd.DataFrame) -> None:
    st.subheader("Report")
    if frame.empty:
        st.info("There is no data to put in a report.")
        return
    summary = {
        "Project": spec["title"],
        "Rows in current filter": len(frame),
        "Generated": datetime.now().strftime("%d %b %Y %H:%M"),
    }
    if spec.get("date_col") in frame.columns and frame[spec["date_col"]].notna().any():
        summary["Date range"] = f"{frame[spec['date_col']].min().date()} to {frame[spec['date_col']].max().date()}"
    st.json(summary)
    show_table(frame, limit=50)
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas

    buffer_path = ROOT / "outputs" / "reports" / "summary.pdf"
    buffer_path.parent.mkdir(parents=True, exist_ok=True)
    pdf = canvas.Canvas(str(buffer_path), pagesize=A4)
    pdf.setFont("Times-Roman", 16)
    pdf.drawString(50, 800, spec["title"])
    pdf.setFont("Times-Roman", 11)
    y = 770
    for key, value in summary.items():
        pdf.drawString(50, y, f"{key}: {value}")
        y -= 18
    pdf.setFont("Times-Roman", 9)
    pdf.drawString(50, 80, "Generated from the filtered table in this application. Figures describe the loaded file only.")
    pdf.save()
    st.download_button("Download PDF summary", buffer_path.read_bytes(), "summary.pdf", "application/pdf")


def auto_kpis(spec: dict, frame: pd.DataFrame) -> list[tuple[str, str]]:
    items = []
    for column, label, digits in spec.get("kpi_measures", []):
        if column in frame.columns and pd.to_numeric(frame[column], errors="coerce").notna().any():
            value = pd.to_numeric(frame[column], errors="coerce").mean()
            items.append((label, f"{value:.{digits}f}"))
    items.append(("Records", f"{len(frame):,}"))
    if spec.get("zone_col") in frame.columns:
        items.append(("Zones in filter", str(frame[spec["zone_col"]].nunique())))
    return items[:4]


def compute_insights(kind: str, frame: pd.DataFrame) -> list[str]:
    if frame.empty:
        return []
    lines: list[str] = []
    if kind == "air":
        line = numeric_insight(frame, "pm2_5", "daily mean PM2.5 (µg/m³)")
        if line:
            lines.append(line)
        if "aqi_category" in frame.columns:
            counts = frame["aqi_category"].dropna().value_counts()
            if not counts.empty:
                lines.append(
                    "Indicative AQI categories in this filter: "
                    + ", ".join(f"{name} {count} days" for name, count in counts.items())
                    + ". The index is calculated in this project from daily mean CAMS concentrations and CPCB breakpoints. It is not a CPCB bulletin."
                )
        if {"zone", "pm2_5"}.issubset(frame.columns) and frame["zone"].nunique() > 1:
            means = frame.groupby("zone")["pm2_5"].mean()
            spread = float(means.max() - means.min())
            lines.append(
                f"The highest zone mean PM2.5 is {means.max():.2f} and the lowest is {means.min():.2f} (spread {spread:.2f}). "
                + (
                    "A spread below 1 µg/m³ means this source is not resolving sector-level differences inside Gurugram."
                    if spread < 1
                    else "Compare zones only as a difference in this modelled field, not as a ranking of official monitors."
                )
            )
            rounded = means.round(2)
            if rounded.duplicated().any():
                lines.append("At least two sampling zones have the same mean PM2.5 when rounded to two decimals. Nearby coordinates can fall in one CAMS grid cell, so equal values are not two confirming monitors.")
        if {"pm2_5", "relative_humidity_2m_mean"}.issubset(frame.columns):
            corr = frame[["pm2_5", "relative_humidity_2m_mean"]].corr().iloc[0, 1]
            if pd.notna(corr):
                lines.append(f"Correlation between PM2.5 and relative humidity in this filter is {corr:.2f}. Correlation is not a cause.")
    elif kind == "rain":
        line = numeric_insight(frame, "precipitation_sum", "daily precipitation (mm)")
        if line:
            lines.append(line)
        if "imd_category" in frame.columns:
            heavy = frame["imd_category"].isin(["Heavy", "Very heavy", "Extremely heavy"]).sum()
            lines.append(f"{int(heavy)} zone-days in this filter fall in IMD heavy, very heavy, or extremely heavy 24-hour rainfall bands. This is a rainfall classification, not a waterlogging record.")
        if "date" in frame.columns and "precipitation_sum" in frame.columns:
            work = frame.dropna(subset=["date"]).copy()
            work["month"] = work["date"].dt.month
            monsoon = work[work["month"].between(6, 9)]["precipitation_sum"].mean()
            other = work[~work["month"].between(6, 9)]["precipitation_sum"].mean()
            if pd.notna(monsoon) and pd.notna(other):
                lines.append(f"Mean daily precipitation is {monsoon:.2f} mm in June–September and {other:.2f} mm in other months, across the zones in this filter.")
        lines.append("No verified waterlogging-incident register was downloaded. Locations of flooding cannot be ranked until the group records incidents.")
    elif kind == "groundwater":
        line = numeric_insight(frame, "water_level_m", "reported groundwater level")
        if line:
            lines.append(line)
        if "well_id" in frame.columns:
            lines.append(f"{frame['well_id'].nunique()} wells appear in the current filter.")
        lines.append("These are groundwater levels from the downloaded CGWB file, not municipal supply hours. A deeper level is not automatically a supply cut.")
    elif kind == "transit":
        if "trips" in frame.columns:
            top = frame.sort_values("trips", ascending=False).head(1)
            if not top.empty:
                name = top.iloc[0].get("stop_name", "a stop")
                lines.append(f"The stop with the most scheduled trips in this filter is {name} ({int(top.iloc[0]['trips'])} trips in the GTFS file). This is the timetable, not a passenger count.")
        if {"zone", "trips"}.issubset(frame.columns):
            medians = frame.groupby("zone")["trips"].median().sort_values()
            if not medians.empty:
                lines.append(f"Lowest median scheduled trips by sampling zone: {medians.index[0]} ({medians.iloc[0]:.0f}). Highest: {medians.index[-1]} ({medians.iloc[-1]:.0f}).")
        lines.append("Passenger demand is not in this file. Underserved here means thinner scheduled service in the GTFS extract, not observed crowding.")
    elif kind == "roads":
        if "highway" in frame.columns:
            counts = frame["highway"].value_counts()
            lines.append("Major road ways in this filter by OpenStreetMap class: " + ", ".join(f"{name} {count}" for name, count in counts.items()) + ".")
        lines.append("This map is a road inventory. It does not contain vehicle counts, speed, or congestion, and it is not a GMDA camera feed.")
    elif kind == "green":
        if "area_m2" in frame.columns and "zone" in frame.columns:
            totals = frame.groupby("zone")["area_m2"].sum().sort_values(ascending=False)
            if not totals.empty and pd.notna(totals.iloc[0]):
                lines.append(
                    f"The sampling zone with the largest summed mapped polygon area is {totals.index[0]} ({totals.iloc[0]/10000:.1f} hectares). "
                    "The sum is of OpenStreetMap polygons whose centres fall nearest that sampling point. It is not a satellite green-cover percentage."
                )
        named = frame["name"].notna().mean() if "name" in frame.columns else None
        if named is not None:
            lines.append(f"{named*100:.0f}% of polygons in this filter have a name in OpenStreetMap. Unnamed polygons are still real mapped features.")
        lines.append("NDVI was not calculated. NASA Earthdata access was not available without a login, so this project stays with mapped green space.")
    elif kind == "parks":
        if "name" in frame.columns:
            lines.append(f"{int(frame['name'].notna().sum())} of {len(frame)} park or garden polygons have a name. Visitor counts are not part of OpenStreetMap and are not estimated here.")
        if "area_m2" in frame.columns and frame["area_m2"].notna().any():
            biggest = frame.loc[frame["area_m2"].idxmax()]
            label = biggest["name"] if pd.notna(biggest.get("name")) else "an unnamed polygon"
            lines.append(f"Largest mapped park or garden polygon in this filter: {label} ({biggest['area_m2']/10000:.2f} hectares).")
        lines.append("Morning and evening use cannot be compared until visitor observations are entered.")
    elif kind == "waste":
        if "amenity" in frame.columns:
            counts = frame["amenity"].value_counts()
            lines.append("Mapped waste facilities in this filter: " + ", ".join(f"{name} {count}" for name, count in counts.items()) + ".")
        if "zone" in frame.columns:
            counts = frame["zone"].value_counts()
            lines.append(f"Fewest mapped facilities among zones that appear in this filter: {counts.index[-1]} ({int(counts.iloc[-1])}). A missing bin on the map is not proof that the street has no bin.")
        lines.append("Waste accumulation is recorded only through the observation form. This extract does not rank dirty localities.")
    elif kind == "dust":
        if "zone" in frame.columns:
            counts = frame["zone"].value_counts()
            lines.append(f"Most mapped construction features in this filter: {counts.index[0]} ({int(counts.iloc[0])}). This is a land-use count, not a dust measurement.")
        lines.append("DustWatch does not use PM2.5 or AQI. Visible dust severity is recorded only when a student saves an observation.")
    elif kind == "energy":
        if "Appliances" in frame.columns:
            lines.append(f"Mean appliance load in this reference file is {frame['Appliances'].mean():.1f} watt-hours per hour. The house is in Stambruges, Belgium, not a DPS classroom.")
        lines.append("School recommendations stay locked until a classroom meter file is imported. Do not quote these figures as the school's electricity use.")
    elif kind == "retail":
        if "units" in frame.columns:
            line = numeric_insight(frame, "units", "weekly units in the reference shop")
            if line:
                lines.append(line)
        lines.append("The reference series is the UCI Online Retail dataset from a UK retailer in 2010–2011. It is here to demonstrate forecasting. It is not a Gurugram market.")
    elif kind == "books":
        if "subjects" in frame.columns:
            first = frame["subjects"].astype(str).str.split(";").str[0].str.strip()
            top = first[first.str.len() > 0].value_counts().head(3)
            if not top.empty:
                lines.append("Most common first subject in the current catalogue filter: " + ", ".join(f"{name} ({count})" for name, count in top.items()) + ".")
        lines.append("School-library availability is unknown unless a librarian imports the accession file. Open Library records are not the school collection.")
    elif kind == "collected":
        lines.append(f"{len(frame)} saved observations are in the current filter.")
        if "data_origin" in frame.columns:
            lines.append("Data origins: " + ", ".join(sorted(frame["data_origin"].astype(str).unique())) + ".")
        lines.append("Totals below describe only the rows that have been saved. They do not describe Gurugram as a whole.")
    return lines


def numeric_insight(frame: pd.DataFrame, column: str, label: str) -> str | None:
    if column not in frame.columns or frame[column].notna().sum() == 0:
        return None
    index = frame[column].idxmax()
    row = frame.loc[index]
    where = []
    for key in ("zone", "date", "stop_name", "name", "well_id"):
        if key in frame.columns and pd.notna(row[key]):
            value = row[key]
            if hasattr(value, "date"):
                value = value.date()
            where.append(str(value))
    place = ", ".join(where) if where else "the loaded file"
    return f"Highest {label} in the current filter is {row[column]:.2f} ({place})."


def run(spec: dict, page: str) -> None:
    boot(spec)
    frame = read_csv(spec["primary_file"]) if spec.get("primary_file") else pd.DataFrame()
    from src import desk
    menu = desk.menu_for(spec, frame)
    choice = st.sidebar.radio("Menu", menu, key="main_menu")
    if choice == "Home":
        desk.home(spec, frame)
        return
    if choice == "Help":
        desk.help_page(spec)
        return
    if choice in {"Public data", "Reference data"}:
        page = "explorer"
    elif choice == "Map":
        page = "map"
    elif choice == "Model":
        page = "model"
    elif choice == "About":
        page = "about"
    filtered = filter_frame(spec, frame) if page not in {"about", "model", "collect", "lab"} else frame
    if page == "overview":
        desk.home(spec, frame)
    elif page == "explorer":
        if require_frame(filtered, "Nothing to explore yet."):
            kpis(auto_kpis(spec, filtered))
            charts(spec, filtered)
            insights_page(compute_insights(spec.get("insight_kind", ""), filtered))
            show_table(filtered)
    elif page == "map":
        map_panel(spec, filtered if not filtered.empty else frame)
    elif page == "predict":
        predict_page(spec, frame)
    elif page == "quality":
        quality_page(spec, filtered if not filtered.empty else frame)
    elif page == "model":
        model_page(spec)
    elif page == "collect":
        collect_page(spec)
    elif page == "report":
        report_page(spec, filtered if not filtered.empty else frame)
    elif page == "about":
        about_page(spec)
    elif page == "lab":
        spec["lab_fn"]()
    elif page.startswith("extra:"):
        name = page.split(":", 1)[1]
        handler = spec.get("extra_pages", {}).get(name)
        if handler is None:
            st.info("This page is not configured.")
        else:
            handler(filtered if isinstance(filtered, pd.DataFrame) else frame)
    else:
        st.info("This page is not configured.")
