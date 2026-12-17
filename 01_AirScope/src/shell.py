"""Interface helpers copied into each project so the app can run on its own."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from io import BytesIO
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]


PROFILES = {
    "AirScope": "field",
    "RainRoute": "field",
    "JalTrack": "field",
    "GreenMap AI": "field",
    "DustWatch": "field",
    "TrafficPulse": "mobility",
    "TransitWise": "mobility",
    "ParkPulse": "mobility",
    "CleanGurugram": "mobility",
    "RoadCare AI": "photo",
    "BinSmart": "photo",
    "PlantPal": "photo",
    "LibraryLens": "catalogue",
    "ClassSense": "operations",
    "FoodWise": "operations",
    "AquaClass": "operations",
    "ShopSmart": "operations",
    "CivicVoice": "operations",
}

PROFILE_CSS = {
    "field": "font-family: Georgia, 'Palatino Linotype', serif;",
    "mobility": "font-family: 'Trebuchet MS', 'Segoe UI', sans-serif;",
    "photo": "font-family: Bahnschrift, 'Segoe UI', sans-serif;",
    "catalogue": "font-family: Georgia, 'Iowan Old Style', serif;",
    "operations": "font-family: 'Segoe UI', Calibri, sans-serif;",
}


def profile_for(spec: dict) -> str:
    return PROFILES.get(spec.get("title", ""), "field")


def boot(spec: dict, profile: str | None = None) -> None:
    profile = profile or profile_for(spec)
    colors = spec["colors"]
    font = PROFILE_CSS[profile]
    sidebar = "collapsed" if profile == "photo" else "expanded"
    radius = "0" if profile == "operations" else "22px" if profile == "catalogue" else "8px"
    st.set_page_config(
        page_title=spec["title"],
        page_icon=spec.get("icon", "●"),
        layout="wide",
        initial_sidebar_state=sidebar,
    )
    st.markdown(
        f"""
        <style>
        .stApp {{ background: {colors['bg']}; color: {colors['ink']}; {font} }}
        h1, h2, h3 {{ letter-spacing: -0.03em; {font} }}
        section[data-testid="stSidebar"] {{
            width: 248px !important; min-width: 248px !important;
            background: {colors['panel']};
        }}
        section[data-testid="stSidebar"] > div {{ width: 248px !important; }}
        .hero {{
            background: {colors['panel']};
            border: 1px solid {colors['line']};
            border-left: 8px solid {colors['accent']};
            border-radius: {radius};
            padding: {('10px 16px' if profile == 'field' else '16px 18px')};
            margin-bottom: 10px;
        }}
        .mark {{
            display: inline-flex; align-items: center; justify-content: center;
            width: 36px; height: 36px; border-radius: {radius};
            background: {colors['accent']}; color: {colors['on_accent']};
            font-weight: 700; margin-right: 12px;
        }}
        .kicker {{ color: {colors['accent']}; font-size: 0.72rem; letter-spacing: 0.16em;
                   text-transform: uppercase; margin: 0; }}
        .subtitle {{ color: {colors['muted']}; margin-top: 4px; font-size: 0.95rem; }}
        .banner {{
            background: {colors['panel']};
            border-left: 4px solid {colors['warn']};
            padding: 8px 12px; border-radius: {radius}; margin: 4px 0 12px 0;
            color: {colors['ink']};
        }}
        div[data-testid="stMetric"] {{
            background: {colors['panel']};
            border: 1px solid {colors['line']};
            border-top: 3px solid {colors['accent']};
            border-radius: {radius}; padding: 6px 10px;
        }}
        div[role="radiogroup"] label {{
            background: {colors['panel']};
            border: 1px solid {colors['line']};
            border-radius: 999px;
            padding: 2px 8px;
        }}
        [data-testid="stToolbar"] {{visibility: hidden; height: 0;}}
        #MainMenu {{visibility: hidden;}}
        footer {{visibility: hidden;}}
        </style>
        """,
        unsafe_allow_html=True,
    )
    if profile == "photo":
        st.markdown(
            f"""
            <div class="hero">
              <p class="kicker">{spec['kicker']} · photograph first</p>
              <h1 style="margin:4px 0 0 0;font-size:1.8rem;">{spec['title']}</h1>
              <div class="subtitle">{spec['tagline']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    elif profile == "catalogue":
        st.markdown(
            f"""
            <div class="hero">
              <p class="kicker">{spec['kicker']}</p>
              <h1 style="margin:6px 0 0 0;font-size:2.2rem;font-weight:500;">{spec['title']}</h1>
              <div class="subtitle">{spec['tagline']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"""
            <div class="hero">
              <p class="kicker">{spec['kicker']}</p>
              <div style="display:flex;align-items:center;margin-top:6px;">
                <div class="mark">{spec['mark']}</div>
                <div>
                  <h1 style="margin:0;font-size:1.45rem;">{spec['title']}</h1>
                  <div class="subtitle">{spec['tagline']}</div>
                </div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    if spec.get("banner"):
        st.markdown(f'<div class="banner">{spec["banner"]}</div>', unsafe_allow_html=True)


def launch(spec: dict, pages: list[tuple[str, callable]]) -> None:
    profile = profile_for(spec)
    boot(spec, profile)
    labels = [name for name, _ in pages]
    stamp = data_timestamp(spec.get("primary_file"))
    if profile == "photo":
        st.caption("Delhi Public School Sushant Lok · Gurugram · 2026–27" + (f" · file updated {stamp}" if stamp else ""))
        choice = st.radio("Menu", labels, horizontal=True, label_visibility="collapsed")
    else:
        st.sidebar.markdown(f"**{spec['title']}**")
        st.sidebar.caption("Delhi Public School Sushant Lok · Gurugram · 2026–27")
        if stamp:
            st.sidebar.caption(f"Primary file updated {stamp}")
        choice = st.sidebar.radio("Menu", labels, label_visibility="collapsed")
    for name, handler in pages:
        if name == choice:
            handler(spec)
            return


def data_timestamp(relative: str | None) -> str | None:
    if not relative:
        return None
    path = ROOT / relative
    if not path.exists():
        return None
    return datetime.fromtimestamp(path.stat().st_mtime).strftime("%d %b %Y, %H:%M")


def load_csv(relative: str) -> pd.DataFrame:
    path = ROOT / relative
    if not path.exists() or path.stat().st_size < 10:
        return pd.DataFrame()
    frame = pd.read_csv(path)
    for column in frame.columns:
        if column in {"date", "week", "when", "day", "InvoiceDate"} or str(column).endswith("_date"):
            frame[column] = pd.to_datetime(frame[column], errors="coerce")
    return frame


def read_metrics() -> dict:
    path = ROOT / "models" / "metrics.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def kpis(items: list[tuple[str, str]]) -> None:
    if not items:
        return
    columns = st.columns(len(items))
    for column, (label, value) in zip(columns, items):
        column.metric(label, value)


def _style(spec: dict, figure, title: str):
    figure.update_layout(
        title=title,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color=spec["colors"]["ink"],
        margin=dict(l=10, r=10, t=48, b=10),
        legend_title_text="",
    )
    return figure


def line_chart(spec, frame, x, y, title, color=None) -> None:
    if frame.empty or x not in frame.columns or y not in frame.columns:
        st.info(f"No rows for {title}.")
        return
    work = frame.dropna(subset=[x, y])
    if color and color in work.columns and work[color].nunique() > 8:
        work = work.groupby(x, as_index=False)[y].mean()
        color = None
        title = title + " — mean of the areas in this filter"
    figure = px.line(work, x=x, y=y, color=color, title=title) if color else px.line(work, x=x, y=y, title=title)
    st.plotly_chart(_style(spec, figure, title), use_container_width=True)


def bar_chart(spec, labels, values, title: str) -> None:
    figure = px.bar(x=list(labels), y=list(values), title=title)
    figure.update_layout(xaxis_title="", yaxis_title="")
    st.plotly_chart(_style(spec, figure, title), use_container_width=True)


def scatter(spec, frame, x, y, title, color=None) -> None:
    if frame.empty or x not in frame.columns or y not in frame.columns:
        st.info(f"No rows for {title}.")
        return
    figure = px.scatter(frame, x=x, y=y, color=color, opacity=0.65, title=title)
    st.plotly_chart(_style(spec, figure, title), use_container_width=True)


def show_table(frame: pd.DataFrame, limit: int = 400, file_name: str = "export.csv") -> None:
    if frame.empty:
        st.info("No rows to show.")
        return
    st.dataframe(frame.head(limit), use_container_width=True, hide_index=True)
    st.download_button(
        "Download this table as CSV",
        data=frame.to_csv(index=False).encode("utf-8"),
        file_name=file_name,
        mime="text/csv",
    )
    st.caption(f"Showing {min(limit, len(frame))} of {len(frame)} rows.")


def map_points(spec, frame, lat="latitude", lon="longitude", popup_cols=None, value_col=None, limit=1500) -> None:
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

    canvas = folium.Map(location=[points[lat].mean(), points[lon].mean()], zoom_start=11, tiles="OpenStreetMap")
    cluster = MarkerCluster()
    popup_cols = popup_cols or []
    vmin = vmax = None
    if value_col and value_col in points.columns:
        numeric = pd.to_numeric(points[value_col], errors="coerce")
        if numeric.notna().any():
            vmin, vmax = float(numeric.min()), float(numeric.max())
    for row in points.head(limit).itertuples(index=False):
        record = row._asdict()
        bits = []
        for column in popup_cols:
            if column in record and pd.notna(record[column]):
                bits.append(f"<b>{column}</b>: {record[column]}")
        color = spec["colors"]["accent"]
        if vmin is not None and value_col in record and pd.notna(record[value_col]) and vmax > vmin:
            share = (float(record[value_col]) - vmin) / (vmax - vmin)
            color = _heat(share)
        folium.CircleMarker(
            location=[record[lat], record[lon]],
            radius=7,
            color=color,
            fill=True,
            fill_opacity=0.8,
            popup=folium.Popup("<br>".join(bits) or spec["title"], max_width=320),
        ).add_to(cluster)
    cluster.add_to(canvas)
    st_folium(canvas, height=520, use_container_width=True)
    if len(points) > limit:
        st.caption(f"The map shows the first {limit} points. The table includes the full filter.")


def map_lines(spec, polylines: list[list[tuple[float, float]]], caption: str = "") -> None:
    import folium
    from streamlit_folium import st_folium

    if not polylines:
        st.info("No route shape is available for this selection.")
        return
    first = polylines[0][0]
    canvas = folium.Map(location=list(first), zoom_start=12, tiles="OpenStreetMap")
    for line in polylines:
        folium.PolyLine(line, color=spec["colors"]["accent"], weight=4, opacity=0.85).add_to(canvas)
    st_folium(canvas, height=520, use_container_width=True)
    if caption:
        st.caption(caption)


def _heat(share: float) -> str:
    share = min(max(share, 0.0), 1.0)
    # green to amber to red
    if share < 0.5:
        return "#1fa97a"
    if share < 0.75:
        return "#e0a100"
    return "#dc2626"


def pdf_download(spec: dict, title: str, lines: list[str], file_name: str = "report.pdf") -> None:
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    pdf.setFont("Times-Roman", 16)
    pdf.drawString(50, 800, spec["title"])
    pdf.setFont("Times-Roman", 12)
    pdf.drawString(50, 778, title)
    pdf.setFont("Times-Roman", 10)
    y = 752
    for line in lines:
        if y < 60:
            pdf.showPage()
            pdf.setFont("Times-Roman", 10)
            y = 800
        pdf.drawString(50, y, str(line)[:110])
        y -= 14
    pdf.setFont("Times-Roman", 8)
    pdf.drawString(50, 40, "Generated from the files loaded in this application. Figures describe those files only.")
    pdf.save()
    st.download_button("Download PDF report", buffer.getvalue(), file_name, "application/pdf")


def show_model_card() -> None:
    metrics = read_metrics()
    if not metrics or metrics.get("trained") is False:
        st.info(metrics.get("reason") or "A scored model is not saved for this project yet.")
        return
    columns = st.columns(3)
    columns[0].metric("Method", str(metrics.get("selected_model") or metrics.get("algorithm") or "Saved model"))
    if "test_mae" in metrics:
        columns[1].metric("Test MAE", f"{metrics['test_mae']:.3f}")
        columns[2].metric("Test R²", f"{metrics['test_r2']:.3f}")
    elif "precision_at_5_same_first_subject" in metrics:
        precision = metrics["precision_at_5_same_first_subject"]
        columns[1].metric("Precision at 5", "n/a" if precision is None else f"{precision:.3f}")
        columns[2].metric("Test works", str(metrics.get("test_rows")))
    elif "test_accuracy" in metrics:
        columns[1].metric("Held-out accuracy", f"{metrics['test_accuracy']:.3f}")
        columns[2].metric("Test rows", str(metrics.get("test_rows")))
    if metrics.get("task"):
        st.caption(metrics["task"])
    if metrics.get("split"):
        st.write(metrics["split"])
    if metrics.get("validation_comparison"):
        comparison = pd.DataFrame(metrics["validation_comparison"])
        st.dataframe(comparison, use_container_width=True, hide_index=True)
    if "baseline_test_mae" in metrics:
        st.markdown(
            f"Historical-mean baseline on the same test rows: MAE {metrics['baseline_test_mae']:.3f}, "
            f"R² {metrics.get('baseline_test_r2', float('nan')):.3f}."
        )
    if "persistence_test_mae" in metrics:
        st.markdown(f"Persistence baseline (tomorrow equals today) test MAE: {metrics['persistence_test_mae']:.3f}.")
    if metrics.get("interpretation"):
        st.info(metrics["interpretation"])
    if metrics.get("limitation"):
        st.warning(metrics["limitation"])


def score_model(model_file: str, row: dict) -> float:
    import joblib

    model = joblib.load(ROOT / model_file)
    frame = pd.DataFrame([row])
    prediction = model.predict(frame)[0]
    return float(prediction)


def rank_means(frame: pd.DataFrame, group: str, value: str) -> pd.DataFrame:
    if frame.empty or group not in frame.columns or value not in frame.columns:
        return pd.DataFrame()
    work = frame.copy()
    work[value] = pd.to_numeric(work[value], errors="coerce")
    ranked = work.groupby(group, as_index=False)[value].mean().dropna()
    return ranked.sort_values(value, ascending=False)


def correlation_table(frame: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    present = [column for column in columns if column in frame.columns]
    if len(present) < 2:
        return pd.DataFrame()
    numeric = frame[present].apply(pd.to_numeric, errors="coerce")
    return numeric.corr().round(3)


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


def haversine_km(lat1, lon1, lat2, lon2) -> float:
    from math import asin, cos, radians, sin, sqrt

    r = 6371.0
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return 2 * r * asin(sqrt(a))


def connect():
    path = ROOT / "database" / "local.db"
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def ensure_table(name: str, columns: dict[str, str]) -> None:
    body = ", ".join(f"{key} {value}" for key, value in columns.items())
    with connect() as conn:
        conn.execute(f"CREATE TABLE IF NOT EXISTS {name} (id INTEGER PRIMARY KEY AUTOINCREMENT, {body})")


def insert_row(name: str, row: dict) -> None:
    keys = list(row.keys())
    marks = ", ".join("?" for _ in keys)
    with connect() as conn:
        conn.execute(
            f"INSERT INTO {name} ({', '.join(keys)}) VALUES ({marks})",
            [row[key] for key in keys],
        )


def read_table(name: str) -> pd.DataFrame:
    path = ROOT / "database" / "local.db"
    if not path.exists():
        return pd.DataFrame()
    with connect() as conn:
        found = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (name,)).fetchone()
        if not found:
            return pd.DataFrame()
        return pd.read_sql_query(f"SELECT * FROM {name} ORDER BY id DESC", conn)


def get_setting(key: str, default: str = "") -> str:
    ensure_table("settings", {"key": "TEXT UNIQUE", "value": "TEXT"})
    with connect() as conn:
        row = conn.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
    return default if row is None else str(row["value"])


def set_setting(key: str, value: str) -> None:
    ensure_table("settings", {"key": "TEXT UNIQUE", "value": "TEXT"})
    with connect() as conn:
        conn.execute(
            "INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (key, value),
        )


def settings_page(spec: dict, notes: list[str]) -> None:
    st.subheader("Settings")
    st.caption("Preferences stay in database/local.db on this computer. They do not change the downloaded source files.")
    current = get_setting("display_name", spec["title"])
    name = st.text_input("Display name for reports", value=current)
    zone = st.text_input("Default area note", value=get_setting("default_zone", "Gurugram"))
    if st.button("Save settings"):
        set_setting("display_name", name.strip() or spec["title"])
        set_setting("default_zone", zone.strip() or "Gurugram")
        st.success("Settings saved.")
    st.markdown("**About the data in this app**")
    for line in notes:
        st.markdown(f"- {line}")
    st.markdown("**Group**")
    for student in spec.get("students", []):
        st.markdown(f"- {student}")
    st.caption("Mentor: Ms. Ranjana Gaur · Delhi Public School Sushant Lok, Gurugram · 2026–27")


def quality_block(frame: pd.DataFrame, date_col: str | None = None, zone_col: str | None = None) -> None:
    if frame.empty:
        st.info("The main data file is not available.")
        return
    items = [("Rows", f"{len(frame):,}"), ("Columns", str(len(frame.columns)))]
    if date_col and date_col in frame.columns and frame[date_col].notna().any():
        items.append(("From", str(frame[date_col].min().date())))
        items.append(("To", str(frame[date_col].max().date())))
    kpis(items[:4])
    if zone_col and zone_col in frame.columns:
        st.caption(f"Areas in this file: {frame[zone_col].nunique()}")
    if "data_origin" in frame.columns:
        st.caption("Origins: " + ", ".join(sorted(frame["data_origin"].astype(str).unique())))
    missing = frame.isna().mean().sort_values(ascending=False).mul(100).round(1)
    missing = missing[missing > 0].head(8)
    if not missing.empty:
        st.markdown("**Largest gaps (percent missing)**")
        st.dataframe(missing.rename("percent_missing"), use_container_width=True)


def pick_zone(frame: pd.DataFrame, column: str = "zone", label: str = "Area") -> pd.DataFrame:
    if frame.empty or column not in frame.columns:
        return frame
    choices = ["All areas"] + sorted(frame[column].dropna().astype(str).unique().tolist())
    picked = st.selectbox(label, choices)
    if picked == "All areas":
        return frame
    return frame[frame[column].astype(str) == picked]


def pick_dates(frame: pd.DataFrame, column: str = "date") -> pd.DataFrame:
    if frame.empty or column not in frame.columns or frame[column].notna().sum() == 0:
        return frame
    start = frame[column].min().date()
    end = frame[column].max().date()
    picked = st.date_input("Date range", value=(start, end), min_value=start, max_value=end)
    if isinstance(picked, tuple) and len(picked) == 2:
        return frame[(frame[column].dt.date >= picked[0]) & (frame[column].dt.date <= picked[1])]
    return frame


def require(frame: pd.DataFrame, message: str) -> bool:
    if frame.empty:
        st.info(message)
        return False
    return True
