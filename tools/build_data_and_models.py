"""Download accessible public data, clean it, and train models for the
Gurugram AI Capstone portfolio. This script does not invent observations.
Sources that fail are recorded and skipped.
"""

from __future__ import annotations

import hashlib
import json
import math
import time
import traceback
import zipfile
from datetime import date, datetime
from io import BytesIO
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import requests
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
)
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "tools" / "cache"
TODAY = date.today().isoformat()
UA = "DPS-SushantLok-Gurugram-AI-Capstone/2026 (educational; school project)"
SESSION = requests.Session()
SESSION.headers.update({"User-Agent": UA})
LOG: list[dict] = []

ZONES = [
    ("Old Gurugram", "Sadar Bazar, Gurugram, Haryana, India"),
    ("Central Gurugram", "Sector 14, Gurugram, Haryana, India"),
    ("Golf Course Road corridor", "DLF Phase 1, Gurugram, Haryana, India"),
    ("Golf Course Extension Road corridor", "Sector 66, Gurugram, Haryana, India"),
    ("Sohna Road", "Badshahpur, Gurugram, Haryana, India"),
    ("Southern Gurugram", "Sector 49, Gurugram, Haryana, India"),
    ("New Gurugram", "Sector 84, Gurugram, Haryana, India"),
    ("Dwarka Expressway corridor", "Sector 109, Gurugram, Haryana, India"),
    ("Manesar and industrial areas", "Manesar, Gurugram, Haryana, India"),
    ("Pataudi", "Pataudi, Gurugram, Haryana, India"),
    ("Farrukhnagar", "Farrukhnagar, Gurugram, Haryana, India"),
    ("Sohna and surrounding areas", "Sohna, Gurugram, Haryana, India"),
]

# CPCB National Air Quality Index closed bands. The severe band is published
# as an open-ended concentration (for example PM2.5 of 250+). This app does
# not invent an upper concentration for that band.
AQI_BANDS = {
    "pm25": [(0, 30, 0, 50), (31, 60, 51, 100), (61, 90, 101, 200), (91, 120, 201, 300), (121, 250, 301, 400), (250, None, 401, 500)],
    "pm10": [(0, 50, 0, 50), (51, 100, 51, 100), (101, 250, 101, 200), (251, 350, 201, 300), (351, 430, 301, 400), (430, None, 401, 500)],
    "no2": [(0, 40, 0, 50), (41, 80, 51, 100), (81, 180, 101, 200), (181, 280, 201, 300), (281, 400, 301, 400), (400, None, 401, 500)],
    "so2": [(0, 40, 0, 50), (41, 80, 51, 100), (81, 380, 101, 200), (381, 800, 201, 300), (801, 1600, 301, 400), (1600, None, 401, 500)],
    "co": [(0, 1.0, 0, 50), (1.1, 2.0, 51, 100), (2.1, 10, 101, 200), (10.1, 17, 201, 300), (17.1, 34, 301, 400), (34, None, 401, 500)],
    "o3": [(0, 50, 0, 50), (51, 100, 51, 100), (101, 168, 101, 200), (169, 208, 201, 300), (209, 748, 301, 400), (748, None, 401, 500)],
}
AQI_CATEGORY = [
    (50, "Good"),
    (100, "Satisfactory"),
    (200, "Moderate"),
    (300, "Poor"),
    (400, "Very Poor"),
    (500, "Severe"),
]


def log(status: str, item: str, detail: str = "") -> None:
    LOG.append({"status": status, "item": item, "detail": detail, "at": datetime.now().isoformat(timespec="seconds")})
    print(f"[{status}] {item} {detail}", flush=True)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download(url: str, dest: Path, timeout: int = 120) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 1000:
        log("skip", dest.name, "already downloaded")
        return True
    try:
        response = SESSION.get(url, timeout=timeout)
        response.raise_for_status()
        content = response.content
        if content[:80].lstrip().lower().startswith(b"<"):
            log("fail", url, "HTML response, not a data file")
            return False
        dest.write_bytes(content)
        log("ok", dest.name, f"{len(content)} bytes")
        return True
    except Exception as exc:
        log("fail", url, str(exc)[:300])
        return False


def get_json(url: str, timeout: int = 90, params: dict | None = None) -> dict | list | None:
    try:
        response = SESSION.get(url, params=params, timeout=timeout)
        response.raise_for_status()
        return response.json()
    except Exception as exc:
        log("fail", url[:160], str(exc)[:300])
        return None


def subindex(value, bands) -> float | None:
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return None
    value = float(value)
    if value < 0:
        return None
    first = bands[0]
    if value <= first[1]:
        blo, bhi, ilo, ihi = first
        if bhi == blo:
            return float(ilo)
        return float(ilo + (ihi - ilo) * (value - blo) / (bhi - blo))
    for blo, bhi, ilo, ihi in bands[1:]:
        if bhi is None:
            if value >= blo:
                return float(ilo)
            continue
        if value <= bhi:
            used = blo if value < blo else value
            return float(ilo + (ihi - ilo) * (used - blo) / (bhi - blo))
    last = bands[-1]
    return float(last[2])


def aqi_category(index: float | None) -> str | None:
    if index is None or (isinstance(index, float) and math.isnan(index)):
        return None
    for limit, name in AQI_CATEGORY:
        if index <= limit:
            return name
    return "Severe"


def geocode_zones() -> pd.DataFrame:
    cached = CACHE / "sampling_zones.csv"
    if cached.exists():
        frame = pd.read_csv(cached)
        if len(frame) >= 12 and {"zone", "latitude", "longitude"}.issubset(frame.columns):
            log("skip", "geocode", f"{len(frame)} cached zones")
            return frame
    rows = []
    for zone, query in ZONES:
        payload = get_json(
            "https://nominatim.openstreetmap.org/search",
            params={"q": query, "format": "jsonv2", "limit": 1},
            timeout=40,
        )
        time.sleep(1.1)
        if not payload:
            log("fail", "geocode", query)
            continue
        hit = payload[0]
        lat, lon = float(hit["lat"]), float(hit["lon"])
        if not (27.8 <= lat <= 29.2 and 76.2 <= lon <= 77.6):
            log("fail", "geocode-bbox", f"{query} -> {lat}, {lon}")
            continue
        rows.append(
            {
                "zone": zone,
                "geocode_query": query,
                "display_name": hit.get("display_name"),
                "latitude": lat,
                "longitude": lon,
                "osm_type": hit.get("osm_type"),
                "osm_id": hit.get("osm_id"),
                "geocode_licence": "OpenStreetMap / ODbL, via Nominatim",
                "geocoded_on": TODAY,
            }
        )
        log("ok", "geocode", f"{zone}: {lat:.5f}, {lon:.5f}")
    frame = pd.DataFrame(rows)
    return frame


def nearest_zone(lat: float, lon: float, zones: pd.DataFrame) -> str:
    best_name, best_d = None, 1e18
    for row in zones.itertuples(index=False):
        dist = (lat - row.latitude) ** 2 + (lon - row.longitude) ** 2
        if dist < best_d:
            best_name, best_d = row.zone, dist
    return best_name


def fetch_open_meteo(zones: pd.DataFrame) -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    air_path = CACHE / "open_meteo_air_hourly.csv"
    weather_path = CACHE / "open_meteo_weather_daily.csv"
    if air_path.exists() and weather_path.exists() and air_path.stat().st_size > 1_000_000:
        present = pd.read_csv(air_path, usecols=["zone"])["zone"].nunique()
        if present >= 12:
            log("skip", "open-meteo", f"{present} zones already cached")
            return
    weather_parts = []
    air_parts = []
    years = [(2023, "2023-01-01", "2023-12-31"), (2024, "2024-01-01", "2024-12-31"), (2025, "2025-01-01", "2025-12-31"), (2026, "2026-01-01", "2026-11-20")]
    for zone in zones.itertuples(index=False):
        weather = get_json(
            "https://archive-api.open-meteo.com/v1/archive",
            params={
                "latitude": zone.latitude,
                "longitude": zone.longitude,
                "start_date": "2023-01-01",
                "end_date": "2026-11-20",
                "daily": "temperature_2m_max,temperature_2m_min,temperature_2m_mean,relative_humidity_2m_mean,precipitation_sum,rain_sum,wind_speed_10m_max",
                "timezone": "Asia/Kolkata",
            },
            timeout=120,
        )
        if weather and "daily" in weather:
            daily = pd.DataFrame(weather["daily"])
            daily["zone"] = zone.zone
            daily["latitude"] = zone.latitude
            daily["longitude"] = zone.longitude
            weather_parts.append(daily)
            log("ok", "weather", f"{zone.zone} {len(daily)} days")
        for _year, start, end in years:
            air = get_json(
                "https://air-quality-api.open-meteo.com/v1/air-quality",
                params={
                    "latitude": zone.latitude,
                    "longitude": zone.longitude,
                    "start_date": start,
                    "end_date": end,
                    "hourly": "pm10,pm2_5,carbon_monoxide,nitrogen_dioxide,sulphur_dioxide,ozone,us_aqi",
                    "timezone": "Asia/Kolkata",
                },
                timeout=180,
            )
            if not air or "hourly" not in air:
                continue
            hourly = pd.DataFrame(air["hourly"])
            hourly["zone"] = zone.zone
            hourly["latitude"] = zone.latitude
            hourly["longitude"] = zone.longitude
            air_parts.append(hourly)
            log("ok", "air", f"{zone.zone} {_year} {len(hourly)} hours")
    if weather_parts:
        weather_df = pd.concat(weather_parts, ignore_index=True)
        weather_df.to_csv(CACHE / "open_meteo_weather_daily.csv", index=False)
    if air_parts:
        air_df = pd.concat(air_parts, ignore_index=True)
        air_df.to_csv(CACHE / "open_meteo_air_hourly.csv", index=False)


def overpass(query: str) -> dict | None:
    for endpoint in (
        "https://overpass.openstreetmap.fr/api/interpreter",
        "https://overpass-api.de/api/interpreter",
    ):
        try:
            response = SESSION.post(endpoint, data={"data": query}, timeout=50)
            response.raise_for_status()
            return response.json()
        except Exception as exc:
            log("fail", endpoint, str(exc)[:200])
            time.sleep(2)
    return None


def ring_area_m2(points: list[dict]) -> float | None:
    if len(points) < 4:
        return None
    lat0 = sum(point["lat"] for point in points) / len(points)
    kx = 111320 * math.cos(math.radians(lat0))
    ky = 110540
    xs = [point["lon"] * kx for point in points]
    ys = [point["lat"] * ky for point in points]
    area = 0.0
    for index, _x in enumerate(xs):
        nxt = (index + 1) % len(xs)
        area += xs[index] * ys[nxt] - xs[nxt] * ys[index]
    return abs(area) / 2


def fetch_osm() -> None:
    boxes = [
        (28.20, 76.60, 28.40, 76.95),
        (28.20, 76.95, 28.40, 77.16),
        (28.40, 76.60, 28.56, 76.95),
        (28.40, 76.95, 28.56, 77.16),
    ]
    green_rows, waste_rows, construction_rows, road_rows = [], [], [], []
    for south, west, north, east in boxes:
        bbox = f"{south},{west},{north},{east}"
        green = overpass(
            f"""
            [out:json][timeout:25];
            (
              way["leisure"="park"]({bbox});
              way["leisure"="garden"]({bbox});
              way["landuse"="forest"]({bbox});
              way["landuse"="grass"]({bbox});
              way["natural"="wood"]({bbox});
            );
            out center tags;
            """
        )
        if green:
            for element in green.get("elements", []):
                center = element.get("center") or {}
                tags = element.get("tags") or {}
                if "lat" not in center:
                    continue
                green_rows.append(
                    {
                        "osm_type": element.get("type"),
                        "osm_id": element.get("id"),
                        "name": tags.get("name"),
                        "green_class": tags.get("leisure") or tags.get("landuse") or tags.get("natural"),
                        "leisure": tags.get("leisure"),
                        "landuse": tags.get("landuse"),
                        "natural": tags.get("natural"),
                        "latitude": center.get("lat"),
                        "longitude": center.get("lon"),
                        "area_m2": None,
                        "area_note": "Centre point only. Full polygon geometry was not requested, so area is not calculated.",
                        "source": "OpenStreetMap Overpass",
                    }
                )
            log("ok", "osm-green", f"{bbox} {len(green.get('elements', []))} elements")
        time.sleep(1)
        waste = overpass(
            f"""
            [out:json][timeout:25];
            (
              node["amenity"="waste_basket"]({bbox});
              node["amenity"="waste_disposal"]({bbox});
              node["amenity"="recycling"]({bbox});
            );
            out tags center;
            """
        )
        if waste:
            for element in waste.get("elements", []):
                tags = element.get("tags") or {}
                waste_rows.append(
                    {
                        "osm_type": element.get("type"),
                        "osm_id": element.get("id"),
                        "amenity": tags.get("amenity"),
                        "name": tags.get("name"),
                        "recycling_type": tags.get("recycling_type"),
                        "latitude": element.get("lat"),
                        "longitude": element.get("lon"),
                        "source": "OpenStreetMap Overpass",
                    }
                )
            log("ok", "osm-waste", f"{bbox} {len(waste.get('elements', []))} nodes")
        time.sleep(1)
        construction = overpass(
            f"""
            [out:json][timeout:25];
            (
              way["landuse"="construction"]({bbox});
              way["construction"]({bbox});
            );
            out center tags;
            """
        )
        if construction:
            for element in construction.get("elements", []):
                center = element.get("center") or {}
                tags = element.get("tags") or {}
                if "lat" not in center:
                    continue
                construction_rows.append(
                    {
                        "osm_type": element.get("type"),
                        "osm_id": element.get("id"),
                        "name": tags.get("name"),
                        "landuse": tags.get("landuse"),
                        "construction": tags.get("construction"),
                        "latitude": center.get("lat"),
                        "longitude": center.get("lon"),
                        "source": "OpenStreetMap Overpass",
                    }
                )
            log("ok", "osm-construction", f"{bbox} {len(construction.get('elements', []))} ways")
        time.sleep(1)
        roads = overpass(
            f"""
            [out:json][timeout:25];
            (
              way["highway"~"^(motorway|trunk|primary|secondary|tertiary)$"]({bbox});
            );
            out center tags;
            """
        )
        if roads:
            for element in roads.get("elements", []):
                center = element.get("center") or {}
                tags = element.get("tags") or {}
                if "lat" not in center:
                    continue
                road_rows.append(
                    {
                        "osm_type": element.get("type"),
                        "osm_id": element.get("id"),
                        "name": tags.get("name"),
                        "highway": tags.get("highway"),
                        "lanes": tags.get("lanes"),
                        "maxspeed": tags.get("maxspeed"),
                        "surface": tags.get("surface"),
                        "latitude": center.get("lat"),
                        "longitude": center.get("lon"),
                        "source": "OpenStreetMap Overpass",
                    }
                )
            log("ok", "osm-roads", f"{bbox} {len(roads.get('elements', []))} ways")
        time.sleep(1)
    pd.DataFrame(green_rows).to_csv(CACHE / "osm_green.csv", index=False)
    pd.DataFrame(waste_rows).to_csv(CACHE / "osm_waste.csv", index=False)
    pd.DataFrame(construction_rows).to_csv(CACHE / "osm_construction.csv", index=False)
    pd.DataFrame(road_rows).to_csv(CACHE / "osm_roads.csv", index=False)


def fetch_catalogues() -> None:
    download(
        "https://raw.githubusercontent.com/reclaimchennai/India_GTFS/main/haryana/gurugram/bus.zip",
        CACHE / "gmcbl_gurugram_gtfs.zip",
        timeout=120,
    )
    download(
        "https://nwdp.nwic.gov.in/dataset/956add67-cba9-41a5-9d5c-96d73db44aef/resource/1386c95c-14e4-4dae-9697-bc738d23a30e/download/gwl_manual_quarterly_cgwb_hr_1991_2020.csv",
        CACHE / "cgwb_hr_gwl_1991_2020.csv",
        timeout=180,
    )
    download(
        "https://nwdp.nwic.gov.in/dataset/956add67-cba9-41a5-9d5c-96d73db44aef/resource/62fe9597-ddd1-4372-a7f5-bd62481beab3/download/gwl_manual_quarterly_cgwb_hr_2021_2025.csv",
        CACHE / "cgwb_hr_gwl_2021_2025.csv",
        timeout=180,
    )
    for url, name in (
        ("https://archive.ics.uci.edu/static/public/374/appliances+energy+prediction.zip", "uci_appliances.zip"),
        ("https://archive.ics.uci.edu/ml/machine-learning-databases/00374/energydata_complete.csv", "energydata_complete.csv"),
        ("https://archive.ics.uci.edu/static/public/352/online+retail.zip", "uci_online_retail.zip"),
    ):
        download(url, CACHE / name, timeout=180)
    books = []
    queries = [
        "gurugram",
        "environment india",
        "indian history",
        "mathematics",
        "computer science",
        "public health",
        "climate",
        "water conservation",
    ]
    for query in queries:
        payload = get_json(
            "https://openlibrary.org/search.json",
            params={
                "q": query,
                "limit": 40,
                "fields": "key,title,author_name,first_publish_year,subject,isbn,language,number_of_pages_median",
            },
            timeout=60,
        )
        if not payload:
            continue
        for doc in payload.get("docs", []):
            books.append(
                {
                    "work_key": doc.get("key"),
                    "title": doc.get("title"),
                    "authors": "; ".join((doc.get("author_name") or [])[:4]),
                    "first_publish_year": doc.get("first_publish_year"),
                    "subjects": "; ".join((doc.get("subject") or [])[:8]),
                    "isbn": (doc.get("isbn") or [None])[0],
                    "language": "; ".join((doc.get("language") or [])[:3]),
                    "pages": doc.get("number_of_pages_median"),
                    "search_query": query,
                    "source": "Open Library Search API",
                }
            )
        log("ok", "openlibrary", f"{query} {len(payload.get('docs', []))} docs")
        time.sleep(0.4)
    if books:
        pd.DataFrame(books).drop_duplicates("work_key").to_csv(CACHE / "open_library_books.csv", index=False)
    # Record access attempts that are expected to need credentials.
    for url, label in (
        ("https://api.openaq.org/v3/locations?bbox=76.6,28.2,77.16,28.56&limit=5", "OpenAQ v3"),
        ("https://api.data.gov.in/resource/3b01bcb8-0b14-4abf-b6f2-c1bfd384ba69?format=json&limit=1", "data.gov.in sample resource"),
    ):
        try:
            response = SESSION.get(url, timeout=30)
            log("note", label, f"HTTP {response.status_code} {response.text[:180].replace(chr(10), ' ')}")
        except Exception as exc:
            log("fail", label, str(exc)[:200])


def read_table(path: Path) -> pd.DataFrame:
    sample = path.read_bytes()[:400].lstrip()
    if sample.lower().startswith(b"<"):
        raise ValueError(f"{path.name} is HTML, not a table")
    for encoding in ("utf-8-sig", "utf-8", "latin-1"):
        try:
            preview = path.read_text(encoding=encoding)[:3000]
            break
        except UnicodeDecodeError:
            preview = ""
    separator = ";" if preview.count(";") > preview.count(",") else ","
    frame = pd.read_csv(path, sep=separator, encoding=encoding, low_memory=False)
    frame.columns = [str(column).strip() for column in frame.columns]
    return frame


def find_column(frame: pd.DataFrame, needles: list[str], avoid: list[str] | None = None) -> str | None:
    avoided = [item.replace(" ", "") for item in (avoid or [])]
    for column in frame.columns:
        lowered = column.lower().replace(" ", "")
        if any(item in lowered for item in avoided):
            continue
        if any(needle.replace(" ", "") in lowered for needle in needles):
            return column
    return None


def project_dir(name: str) -> Path:
    path = ROOT / name
    for sub in ("data/raw", "data/processed", "data/sample", "data/collected", "models", "src", "pages", "documentation", "logbook", "outputs/charts", "outputs/screenshots", "outputs/reports", "outputs/predictions", "presentation", "tests"):
        (path / sub).mkdir(parents=True, exist_ok=True)
    return path


def assign_zones(frame: pd.DataFrame, zones: pd.DataFrame) -> pd.DataFrame:
    frame = frame.copy()
    frame["zone"] = [
        nearest_zone(lat, lon, zones) if pd.notna(lat) and pd.notna(lon) else None
        for lat, lon in zip(frame["latitude"], frame["longitude"])
    ]
    return frame


def build_air_and_rain(zones: pd.DataFrame) -> None:
    air_path = CACHE / "open_meteo_air_hourly.csv"
    weather_path = CACHE / "open_meteo_weather_daily.csv"
    if not air_path.exists() or not weather_path.exists():
        log("fail", "air-rain", "missing open-meteo extracts")
        return
    air = pd.read_csv(air_path)
    air["time"] = pd.to_datetime(air["time"])
    air["date"] = air["time"].dt.date.astype(str)
    co_median = pd.to_numeric(air["carbon_monoxide"], errors="coerce").median()
    co_as_mg = pd.to_numeric(air["carbon_monoxide"], errors="coerce")
    co_note = "Open-Meteo carbon_monoxide values were already below 20, treated as mg/m3."
    if pd.notna(co_median) and co_median > 20:
        co_as_mg = co_as_mg / 1000.0
        co_note = f"Open-Meteo carbon_monoxide median was {co_median:.1f}. Values were divided by 1000 to convert micrograms per cubic metre to milligrams per cubic metre before the CPCB CO sub-index."
    air["co_mg"] = co_as_mg
    grouped = air.groupby(["zone", "date", "latitude", "longitude"], as_index=False).agg(
        hours=("pm2_5", "size"),
        pm2_5=("pm2_5", "mean"),
        pm10=("pm10", "mean"),
        no2=("nitrogen_dioxide", "mean"),
        so2=("sulphur_dioxide", "mean"),
        o3=("ozone", "mean"),
        co_mg=("co_mg", "mean"),
        us_aqi_mean=("us_aqi", "mean"),
    )
    indices = []
    for row in grouped.itertuples(index=False):
        parts = {
            "PM2.5": subindex(row.pm2_5, AQI_BANDS["pm25"]),
            "PM10": subindex(row.pm10, AQI_BANDS["pm10"]),
            "NO2": subindex(row.no2, AQI_BANDS["no2"]),
            "SO2": subindex(row.so2, AQI_BANDS["so2"]),
            "CO": subindex(row.co_mg, AQI_BANDS["co"]),
            "O3": subindex(row.o3, AQI_BANDS["o3"]),
        }
        available = {name: value for name, value in parts.items() if value is not None}
        has_pm = "PM2.5" in available or "PM10" in available
        if row.hours >= 16 and has_pm and len(available) >= 3:
            dominant = max(available, key=available.get)
            index = available[dominant]
            category = aqi_category(index)
        else:
            dominant, index, category = None, None, None
        indices.append((index, category, dominant, json.dumps({k: None if v is None else round(v, 1) for k, v in parts.items()})))
    grouped[["indicative_aqi", "aqi_category", "dominant_pollutant", "subindices_json"]] = pd.DataFrame(indices, index=grouped.index)
    weather = pd.read_csv(weather_path)
    weather = weather.rename(columns={"time": "date"})
    merged = grouped.merge(weather, on=["zone", "date", "latitude", "longitude"], how="left")
    merged["data_origin"] = "open_meteo_cams_and_archive"
    merged["co_unit_note"] = co_note
    air_dir = project_dir("01_AirScope")
    air.to_csv(air_dir / "data" / "raw" / "open_meteo_air_hourly.csv", index=False)
    merged.to_csv(air_dir / "data" / "processed" / "daily_air_quality.csv", index=False)
    (air_dir / "data" / "co_unit_note.txt").write_text(co_note, encoding="utf-8")
    rain_dir = project_dir("05_RainRoute")
    rain = weather.copy()
    rain["data_origin"] = "open_meteo_historical_weather"
    rain["imd_category"] = pd.to_numeric(rain["precipitation_sum"], errors="coerce").map(imd_rain_category)
    rain.to_csv(rain_dir / "data" / "raw" / "open_meteo_weather_daily.csv", index=False)
    rain.to_csv(rain_dir / "data" / "processed" / "daily_rainfall.csv", index=False)
    log("ok", "processed-air", f"{len(merged)} daily rows; {co_note}")


def imd_rain_category(mm: float) -> str | None:
    if pd.isna(mm):
        return None
    if mm <= 0:
        return "No rain"
    if mm < 2.5:
        return "Very light"
    if mm <= 15.5:
        return "Light"
    if mm <= 64.4:
        return "Moderate"
    if mm <= 115.5:
        return "Heavy"
    if mm <= 204.4:
        return "Very heavy"
    return "Extremely heavy"


def build_groundwater(zones: pd.DataFrame) -> None:
    frames = []
    for name in ("cgwb_hr_gwl_1991_2020.csv", "cgwb_hr_gwl_2021_2025.csv"):
        path = CACHE / name
        if not path.exists() or path.stat().st_size < 1000:
            log("fail", name, "not available")
            continue
        try:
            frame = read_table(path)
        except Exception as exc:
            log("fail", name, str(exc)[:300])
            continue
        frame["source_file"] = name
        log("ok", "gwl-columns", f"{name}: {list(frame.columns)[:18]}")
        frames.append(frame)
    if not frames:
        return
    raw = pd.concat(frames, ignore_index=True)
    dest = project_dir("06_JalTrack")
    raw.to_csv(dest / "data" / "raw" / "cgwb_haryana_groundwater_quarterly.csv", index=False)
    lat_col = find_column(raw, ["latitude", "lat"])
    lon_col = find_column(raw, ["longitude", "long", "lon"])
    dist_col = find_column(raw, ["district"], avoid=["code", "lgd"])
    level_col = find_column(raw, ["waterlevel", "water_level", "level", "data_value", "gwl"])
    well_col = find_column(raw, ["wellno", "well_no", "site", "station", "location"])
    block_col = find_column(raw, ["block", "tehsil", "tahsil"])
    year_col = find_column(raw, ["year"])
    month_col = find_column(raw, ["month", "monsoon", "season"])
    date_col = find_column(raw, ["date", "acquisition"])
    if not lat_col or not lon_col or not level_col:
        log("fail", "groundwater-schema", f"lat={lat_col} lon={lon_col} level={level_col}")
        (dest / "data" / "processed" / "SCHEMA_NOTES.txt").write_text(
            f"Could not map columns confidently.\nColumns: {list(raw.columns)}\n",
            encoding="utf-8",
        )
        return
    work = pd.DataFrame(
        {
            "well_id": raw[well_col].astype(str) if well_col else raw.index.astype(str),
            "district": raw[dist_col].astype(str) if dist_col else None,
            "block": raw[block_col].astype(str) if block_col else None,
            "latitude": pd.to_numeric(raw[lat_col], errors="coerce"),
            "longitude": pd.to_numeric(raw[lon_col], errors="coerce"),
            "water_level_m": pd.to_numeric(raw[level_col], errors="coerce"),
            "year": pd.to_numeric(raw[year_col], errors="coerce") if year_col else None,
            "month_or_season": raw[month_col].astype(str) if month_col else None,
            "source_date": raw[date_col].astype(str) if date_col else None,
            "source_file": raw["source_file"],
            "level_column_used": level_col,
        }
    )
    if dist_col:
        in_name = work["district"].str.contains("gurugram|gurgaon", case=False, na=False)
    else:
        in_name = pd.Series(False, index=work.index)
    # District name is the authority. The coordinate box only drops wells whose
    # positions fall far outside Gurugram; it does not pull in neighbouring districts.
    work = work[in_name].copy()
    work = work[work["latitude"].between(28.15, 28.60) & work["longitude"].between(76.55, 77.20)]
    work = work.dropna(subset=["latitude", "longitude", "water_level_m"])
    work["selection"] = "district name Gurugram or Gurgaon"
    work = assign_zones(work, zones)
    work["data_origin"] = "cgwb_nwdp"
    work.to_csv(dest / "data" / "processed" / "gurugram_groundwater.csv", index=False)
    log("ok", "groundwater", f"{len(work)} Gurugram-area rows; level column {level_col}")


def load_gtfs() -> dict[str, pd.DataFrame] | None:
    archive = CACHE / "gmcbl_gurugram_gtfs.zip"
    if not archive.exists():
        return None
    tables = {}
    with zipfile.ZipFile(archive) as handle:
        for name in handle.namelist():
            if name.endswith(".txt"):
                tables[Path(name).name] = pd.read_csv(handle.open(name))
    return tables


def build_transit(zones: pd.DataFrame) -> None:
    tables = load_gtfs()
    dest = project_dir("03_TransitWise")
    if not tables or "stops.txt" not in tables:
        log("fail", "gtfs", "stops file missing")
        return
    raw_dir = dest / "data" / "raw" / "gtfs"
    raw_dir.mkdir(parents=True, exist_ok=True)
    for name, frame in tables.items():
        frame.to_csv(raw_dir / name, index=False)
    stops = tables["stops.txt"].copy()
    stops["latitude"] = pd.to_numeric(stops["stop_lat"], errors="coerce")
    stops["longitude"] = pd.to_numeric(stops["stop_lon"], errors="coerce")
    trips = tables["trips.txt"]
    stop_times = tables["stop_times.txt"]
    routes = tables["routes.txt"]
    service = stop_times.merge(trips, on="trip_id", how="left")
    trip_counts = service.groupby("stop_id")["trip_id"].nunique().rename("trips")
    route_counts = service.groupby("stop_id")["route_id"].nunique().rename("routes_serving")
    out = stops.merge(trip_counts, left_on="stop_id", right_index=True, how="left")
    out = out.merge(route_counts, left_on="stop_id", right_index=True, how="left")
    out["trips"] = out["trips"].fillna(0)
    out["routes_serving"] = out["routes_serving"].fillna(0)
    out = out.dropna(subset=["latitude", "longitude"])
    out = assign_zones(out, zones)
    out["data_origin"] = "gmcbl_gtfs_reclaim_city"
    keep = ["stop_id", "stop_name", "latitude", "longitude", "zone", "trips", "routes_serving", "wheelchair_boarding", "data_origin"]
    keep = [column for column in keep if column in out.columns]
    out[keep].to_csv(dest / "data" / "processed" / "stops.csv", index=False)
    routes.to_csv(dest / "data" / "processed" / "routes.csv", index=False)
    log("ok", "transit", f"{len(out)} stops, {len(routes)} routes, {len(trips)} trips")


def build_osm_projects(zones: pd.DataFrame) -> None:
    def load(name: str) -> pd.DataFrame:
        path = CACHE / name
        if not path.exists():
            return pd.DataFrame()
        frame = pd.read_csv(path)
        if frame.empty or "latitude" not in frame.columns:
            return frame
        return assign_zones(frame.dropna(subset=["latitude", "longitude"]), zones)

    green = load("osm_green.csv")
    waste = load("osm_waste.csv")
    construction = load("osm_construction.csv")
    roads = load("osm_roads.csv")
    if not green.empty:
        green = green.drop_duplicates(["osm_type", "osm_id"])
        green["data_origin"] = "openstreetmap"
        dest = project_dir("08_GreenMap_AI")
        green.to_csv(dest / "data" / "raw" / "osm_green_polygons.csv", index=False)
        green.to_csv(dest / "data" / "processed" / "green_spaces.csv", index=False)
        parks = green[green["green_class"].isin(["park", "garden"])].copy()
        park_dir = project_dir("17_ParkPulse")
        parks.to_csv(park_dir / "data" / "raw" / "osm_parks.csv", index=False)
        parks.to_csv(park_dir / "data" / "processed" / "parks.csv", index=False)
        log("ok", "green", f"{len(green)} polygons, {len(parks)} parks/gardens")
    if not waste.empty:
        waste = waste.drop_duplicates(["osm_type", "osm_id"])
        waste["data_origin"] = "openstreetmap"
        dest = project_dir("07_CleanGurugram")
        waste.to_csv(dest / "data" / "raw" / "osm_waste_facilities.csv", index=False)
        waste.to_csv(dest / "data" / "processed" / "waste_facilities.csv", index=False)
        log("ok", "waste", f"{len(waste)} facilities")
    if not construction.empty:
        construction = construction.drop_duplicates(["osm_type", "osm_id"])
        construction["data_origin"] = "openstreetmap"
        dest = project_dir("15_DustWatch")
        construction.to_csv(dest / "data" / "raw" / "osm_construction.csv", index=False)
        construction.to_csv(dest / "data" / "processed" / "construction_sites.csv", index=False)
        log("ok", "construction", f"{len(construction)} sites")
    if not roads.empty:
        roads = roads.drop_duplicates(["osm_type", "osm_id"])
        roads["lanes_num"] = pd.to_numeric(roads["lanes"], errors="coerce")
        roads["data_origin"] = "openstreetmap"
        dest = project_dir("02_TrafficPulse")
        roads.to_csv(dest / "data" / "raw" / "osm_major_roads.csv", index=False)
        roads.to_csv(dest / "data" / "processed" / "major_roads.csv", index=False)
        log("ok", "roads", f"{len(roads)} major road ways")


def build_books() -> None:
    path = CACHE / "open_library_books.csv"
    if not path.exists():
        return
    books = pd.read_csv(path).dropna(subset=["title"])
    books["data_origin"] = "open_library"
    books["school_catalogue_status"] = "Not in the school catalogue until a librarian imports a file"
    dest = project_dir("11_LibraryLens")
    books.to_csv(dest / "data" / "raw" / "open_library_search.csv", index=False)
    books.to_csv(dest / "data" / "processed" / "catalogue.csv", index=False)
    log("ok", "books", f"{len(books)} unique works")


def unpack_reference_energy_and_retail() -> None:
    energy_csv = CACHE / "energydata_complete.csv"
    if not energy_csv.exists():
        archive = CACHE / "uci_appliances.zip"
        if archive.exists():
            try:
                with zipfile.ZipFile(archive) as handle:
                    member = next(name for name in handle.namelist() if name.endswith("energydata_complete.csv"))
                    energy_csv.write_bytes(handle.read(member))
                    log("ok", "uci-energy", member)
            except Exception as exc:
                log("fail", "uci-energy", str(exc)[:200])
    if energy_csv.exists() and energy_csv.stat().st_size > 1000:
        frame = pd.read_csv(energy_csv)
        dest = project_dir("09_ClassSense")
        frame.to_csv(dest / "data" / "raw" / "uci_appliances_energy_belgium_house.csv", index=False)
        frame["date"] = pd.to_datetime(frame["date"])
        hourly = frame.set_index("date").resample("h").mean(numeric_only=True).reset_index()
        hourly["data_origin"] = "uci_appliances_energy_prediction"
        hourly["dataset_label"] = "Reference corpus: one house in Stambruges, Belgium. Not DPS classroom data."
        hourly.to_csv(dest / "data" / "processed" / "reference_hourly_energy.csv", index=False)
        log("ok", "energy", f"{len(hourly)} hourly reference rows")
    retail_zip = CACHE / "uci_online_retail.zip"
    dest = project_dir("16_ShopSmart")
    if retail_zip.exists():
        try:
            with zipfile.ZipFile(retail_zip) as handle:
                member = next(name for name in handle.namelist() if name.lower().endswith((".xlsx", ".xls", ".csv")))
                blob = handle.read(member)
                (dest / "data" / "raw" / Path(member).name).write_bytes(blob)
                if member.lower().endswith(".csv"):
                    retail = pd.read_csv(BytesIO(blob), encoding="latin-1")
                else:
                    retail = pd.read_excel(BytesIO(blob))
                retail["InvoiceDate"] = pd.to_datetime(retail["InvoiceDate"])
                retail = retail[pd.to_numeric(retail["Quantity"], errors="coerce") > 0]
                retail["week"] = retail["InvoiceDate"].dt.to_period("W").dt.start_time
                weekly = retail.groupby("week", as_index=False).agg(units=("Quantity", "sum"), invoices=("InvoiceNo", "nunique"))
                weekly["data_origin"] = "uci_online_retail"
                weekly["dataset_label"] = "Reference corpus: UCI Online Retail, a UK online retailer, 2010-2011. Not a Gurugram shop."
                weekly.to_csv(dest / "data" / "processed" / "reference_weekly_sales.csv", index=False)
                log("ok", "retail", f"{len(weekly)} weekly reference rows from {len(retail)} lines")
        except Exception as exc:
            log("fail", "retail", str(exc)[:300])


def regression_bundle(train, val, test, features_num, features_cat, target):
    transformers = []
    if features_num:
        transformers.append(("num", Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())]), features_num))
    if features_cat:
        transformers.append(("cat", Pipeline([("impute", SimpleImputer(strategy="most_frequent")), ("onehot", OneHotEncoder(handle_unknown="ignore"))]), features_cat))
    pre = ColumnTransformer(transformers)
    candidates = {
        "Historical mean baseline": DummyRegressor(strategy="mean"),
        "Linear regression": LinearRegression(),
        "Random forest": RandomForestRegressor(n_estimators=200, min_samples_leaf=2, random_state=42, n_jobs=-1),
        "Gradient boosting": GradientBoostingRegressor(random_state=42),
    }
    scores = []
    fitted = {}
    for name, model in candidates.items():
        pipe = Pipeline([("pre", pre), ("model", model)])
        pipe.fit(train[features_num + features_cat], train[target])
        pred = pipe.predict(val[features_num + features_cat])
        mae = float(mean_absolute_error(val[target], pred))
        scores.append({"model": name, "val_mae": mae, "val_rmse": float(mean_squared_error(val[target], pred) ** 0.5), "val_r2": float(r2_score(val[target], pred))})
        fitted[name] = pipe
    scores = sorted(scores, key=lambda item: item["val_mae"])
    best_name = scores[0]["model"]
    # A linear model is preferred when it is within 2% of the best validation MAE.
    linear = next(item for item in scores if item["model"] == "Linear regression")
    if linear["val_mae"] <= scores[0]["val_mae"] * 1.02:
        best_name = "Linear regression"
    chosen = fitted[best_name]
    test_pred = chosen.predict(test[features_num + features_cat])
    baseline = fitted["Historical mean baseline"]
    base_pred = baseline.predict(test[features_num + features_cat])
    metrics = {
        "selected_model": best_name,
        "selection_rule": "Lowest validation MAE. Linear regression is kept when its validation MAE is within 2 percent of the best model.",
        "validation_comparison": scores,
        "test_mae": float(mean_absolute_error(test[target], test_pred)),
        "test_rmse": float(mean_squared_error(test[target], test_pred) ** 0.5),
        "test_r2": float(r2_score(test[target], test_pred)),
        "baseline_test_mae": float(mean_absolute_error(test[target], base_pred)),
        "baseline_test_rmse": float(mean_squared_error(test[target], base_pred) ** 0.5),
        "baseline_test_r2": float(r2_score(test[target], base_pred)),
        "train_rows": int(len(train)),
        "validation_rows": int(len(val)),
        "test_rows": int(len(test)),
        "features": features_num + features_cat,
        "target": target,
        "seed": 42,
        "training_date": TODAY,
        "evaluation_domain": "real_held_out_records",
    }
    examples = test[features_num + features_cat].copy()
    examples["actual"] = test[target].to_numpy()
    examples["predicted"] = test_pred
    return chosen, metrics, examples.head(12)


def time_masks(frame: pd.DataFrame, date_col: str):
    dates = sorted(frame[date_col].dropna().unique())
    if len(dates) < 10:
        empty = frame.iloc[0:0]
        return empty, empty, empty, "", ""
    t1 = dates[int(len(dates) * 0.70)]
    t2 = dates[int(len(dates) * 0.85)]
    train = frame[frame[date_col] < t1]
    val = frame[(frame[date_col] >= t1) & (frame[date_col] < t2)]
    test = frame[frame[date_col] >= t2]
    return train, val, test, str(t1), str(t2)


def train_air() -> None:
    path = ROOT / "01_AirScope" / "data" / "processed" / "daily_air_quality.csv"
    if not path.exists():
        return
    frame = pd.read_csv(path)
    frame["date"] = pd.to_datetime(frame["date"])
    frame = frame.sort_values(["zone", "date"])
    frame["pm2_5_next"] = frame.groupby("zone")["pm2_5"].shift(-1)
    frame = frame.dropna(subset=["pm2_5_next"])
    train, val, test, t1, t2 = time_masks(frame, "date")
    features_num = ["pm2_5", "pm10", "no2", "so2", "co_mg", "o3", "temperature_2m_mean", "relative_humidity_2m_mean", "wind_speed_10m_max", "precipitation_sum", "latitude", "longitude"]
    features_num = [column for column in features_num if column in frame.columns]
    model, metrics, examples = regression_bundle(train, val, test, features_num, ["zone"], "pm2_5_next")
    metrics.update(
        {
            "task": "Next-day PM2.5 regression",
            "split": f"Time split by date. Train before {t1}, validation from {t1} to {t2}, test on {t2} and after. The same calendar dates are not shared across splits.",
            "limitation": "Training data are CAMS model concentrations from the Open-Meteo Air Quality API, not CPCB station monitors. Nearby zones can fall in the same atmospheric grid cell. The indicative AQI uses daily means and CPCB breakpoints, and it is not an official CPCB bulletin.",
        }
    )
    dest = ROOT / "01_AirScope" / "models"
    joblib.dump(model, dest / "pm25_next_day.joblib")
    (dest / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    examples.to_csv(ROOT / "01_AirScope" / "outputs" / "predictions" / "test_examples.csv", index=False)
    log("ok", "model-air", f"{metrics['selected_model']} test MAE {metrics['test_mae']:.2f} R2 {metrics['test_r2']:.3f}")


def train_rain() -> None:
    path = ROOT / "05_RainRoute" / "data" / "processed" / "daily_rainfall.csv"
    if not path.exists():
        return
    frame = pd.read_csv(path)
    frame["date"] = pd.to_datetime(frame["date"])
    frame = frame.sort_values(["zone", "date"])
    frame["rain_next"] = frame.groupby("zone")["precipitation_sum"].shift(-1)
    frame["month"] = frame["date"].dt.month
    frame = frame.dropna(subset=["rain_next"])
    train, val, test, t1, t2 = time_masks(frame, "date")
    features_num = ["precipitation_sum", "rain_sum", "temperature_2m_mean", "temperature_2m_max", "wind_speed_10m_max", "month", "latitude", "longitude"]
    features_num = [column for column in features_num if column in frame.columns]
    model, metrics, examples = regression_bundle(train, val, test, features_num, ["zone"], "rain_next")
    # Persistence baseline on the same test rows.
    persist = test["precipitation_sum"].to_numpy()
    metrics["persistence_test_mae"] = float(mean_absolute_error(test["rain_next"], persist))
    metrics["persistence_test_rmse"] = float(mean_squared_error(test["rain_next"], persist) ** 0.5)
    metrics["task"] = "Next-day rainfall regression"
    metrics["split"] = f"Time split. Train before {t1}, validation {t1} to {t2}, test on {t2} and after."
    metrics["limitation"] = "This predicts rainfall amount. It does not predict waterlogging. No verified waterlogging-incident register was available, so incident risk is not modelled."
    if metrics["persistence_test_mae"] + 1e-9 < metrics["test_mae"]:
        metrics["interpretation"] = "On the held-out period, yesterday's rainfall (persistence) had a lower MAE than the selected machine-learning model. The app therefore shows the machine-learning prediction beside the persistence baseline and does not claim that the model is the better rainfall forecast."
    else:
        metrics["interpretation"] = "On the held-out period, the selected model had a lower MAE than persistence."
    dest = ROOT / "05_RainRoute" / "models"
    joblib.dump(model, dest / "next_day_rain.joblib")
    (dest / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    examples.to_csv(ROOT / "05_RainRoute" / "outputs" / "predictions" / "test_examples.csv", index=False)
    log("ok", "model-rain", f"{metrics['selected_model']} test MAE {metrics['test_mae']:.2f}; persistence {metrics['persistence_test_mae']:.2f}")


def train_groundwater() -> None:
    path = ROOT / "06_JalTrack" / "data" / "processed" / "gurugram_groundwater.csv"
    if not path.exists():
        return
    frame = pd.read_csv(path)
    if len(frame) < 40:
        log("note", "model-gwl", f"only {len(frame)} rows; model not trained")
        (ROOT / "06_JalTrack" / "models" / "metrics.json").write_text(
            json.dumps({"trained": False, "reason": f"Only {len(frame)} Gurugram-area rows were available. A predictive model was not trained.", "training_date": TODAY}, indent=2),
            encoding="utf-8",
        )
        return
    frame["when"] = pd.to_datetime(frame["source_date"], format="%d-%m-%Y %H:%M", errors="coerce")
    if frame["when"].notna().sum() < len(frame) * 0.5:
        frame["when"] = pd.to_datetime(frame["year"].astype("Int64").astype(str) + "-01-01", errors="coerce")
    frame = frame.dropna(subset=["when", "water_level_m"]).sort_values(["well_id", "when"])
    frame["level_previous"] = frame.groupby("well_id")["water_level_m"].shift(1)
    frame["year_num"] = frame["when"].dt.year
    train, val, test, t1, t2 = time_masks(frame.dropna(subset=["level_previous"]), "when")
    if min(len(train), len(val), len(test)) < 8:
        log("note", "model-gwl", "split too small")
        return
    features_num = ["level_previous", "year_num", "latitude", "longitude"]
    model, metrics, examples = regression_bundle(train, val, test, features_num, ["zone"], "water_level_m")
    metrics.update(
        {
            "task": "Groundwater level regression",
            "split": f"Time split after creating a previous-level feature. Train before {t1}, validation until {t2}, later records held out.",
            "limitation": "The level is the value reported by CGWB in the downloaded column. The unit follows that source file. This is not a municipal water-supply duration model. Supply hours were not in the CGWB file.",
            "trained": True,
        }
    )
    dest = ROOT / "06_JalTrack" / "models"
    joblib.dump(model, dest / "groundwater_level.joblib")
    (dest / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    examples.to_csv(ROOT / "06_JalTrack" / "outputs" / "predictions" / "test_examples.csv", index=False)
    log("ok", "model-gwl", f"{metrics['selected_model']} test MAE {metrics['test_mae']:.2f}")


def train_transit() -> None:
    path = ROOT / "03_TransitWise" / "data" / "processed" / "stops.csv"
    if not path.exists():
        return
    frame = pd.read_csv(path)
    if frame["zone"].nunique() < 4 or len(frame) < 30:
        log("note", "model-transit", "not enough zonal variety")
        return
    splitter = GroupShuffleSplit(n_splits=1, test_size=0.25, random_state=42)
    train_idx, test_idx = next(splitter.split(frame, groups=frame["zone"]))
    train = frame.iloc[train_idx]
    # Validation is a second group split of the training zones.
    inner = GroupShuffleSplit(n_splits=1, test_size=0.25, random_state=42)
    fit_idx, val_idx = next(inner.split(train, groups=train["zone"]))
    fit = train.iloc[fit_idx]
    val = train.iloc[val_idx]
    test = frame.iloc[test_idx]
    model, metrics, examples = regression_bundle(fit, val, test, ["latitude", "longitude"], ["zone"], "trips")
    metrics.update(
        {
            "task": "Bus-stop service intensity regression",
            "target_meaning": "Number of distinct GTFS trips that list the stop. This is scheduled service, not observed passenger demand.",
            "split": "Group split by sampling zone so entire zones are held out of training.",
            "test_zones": sorted(test["zone"].dropna().unique().tolist()),
            "limitation": "A model can describe how scheduled service varies with location. It cannot estimate ridership until passenger counts are collected.",
        }
    )
    dest = ROOT / "03_TransitWise" / "models"
    joblib.dump(model, dest / "stop_service.joblib")
    (dest / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    examples.to_csv(ROOT / "03_TransitWise" / "outputs" / "predictions" / "test_examples.csv", index=False)
    log("ok", "model-transit", f"{metrics['selected_model']} test MAE {metrics['test_mae']:.1f} R2 {metrics['test_r2']:.3f}")


def train_library() -> None:
    path = ROOT / "11_LibraryLens" / "data" / "processed" / "catalogue.csv"
    if not path.exists():
        return
    books = pd.read_csv(path).fillna("")
    books = books[books["title"].str.len() > 0].reset_index(drop=True)
    if len(books) < 40:
        return
    rng = np.random.default_rng(42)
    order = rng.permutation(len(books))
    cut = int(len(books) * 0.8)
    train = books.iloc[order[:cut]].reset_index(drop=True)
    test = books.iloc[order[cut:]].reset_index(drop=True)
    train_text = (train["title"] + " " + train["subjects"]).str.lower()
    test_text = (test["title"] + " " + test["subjects"]).str.lower()
    vector = TfidfVectorizer(stop_words="english", max_features=4000, ngram_range=(1, 2), min_df=1)
    train_matrix = vector.fit_transform(train_text)
    test_matrix = vector.transform(test_text)
    # Precision at 5: share of recommendations whose first listed subject matches the query book's first subject.
    hits = []
    sample = min(80, len(test))
    for index in range(sample):
        query = test.iloc[index]
        query_subject = query["subjects"].split(";")[0].strip().lower()
        if not query_subject:
            continue
        scores = (train_matrix @ test_matrix[index].T).toarray().ravel()
        top = np.argsort(scores)[-5:]
        matched = 0
        for rank in top:
            subject = train.iloc[rank]["subjects"].split(";")[0].strip().lower()
            if subject and subject == query_subject:
                matched += 1
        hits.append(matched / 5)
    precision = float(np.mean(hits)) if hits else None
    metrics = {
        "task": "Content-based book recommendation",
        "algorithm": "TF-IDF cosine similarity",
        "trained": True,
        "evaluation_domain": "real_open_library_records",
        "train_rows": int(len(train)),
        "test_rows": int(len(test)),
        "precision_at_5_same_first_subject": precision,
        "queries_scored": len(hits),
        "split": "Random 80/20 split of Open Library works, seed 42. The vectoriser is fit only on the training works.",
        "limitation": "Precision here means that a recommendation shares the query book's first Open Library subject. It is not a measure of whether a student liked the book. No school borrowing records were available. School availability is unknown.",
        "training_date": TODAY,
        "seed": 42,
    }
    dest = ROOT / "11_LibraryLens" / "models"
    joblib.dump({"vectorizer": vector, "train_index": train[["work_key", "title", "authors", "subjects", "first_publish_year"]]}, dest / "recommender.joblib")
    (dest / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    log("ok", "model-library", f"P@5 {precision}")


def train_energy() -> None:
    path = ROOT / "09_ClassSense" / "data" / "processed" / "reference_hourly_energy.csv"
    if not path.exists():
        return
    frame = pd.read_csv(path)
    frame["date"] = pd.to_datetime(frame["date"])
    frame = frame.sort_values("date")
    frame["appliances_next"] = frame["Appliances"].shift(-1)
    frame["hour"] = frame["date"].dt.hour
    frame["dow"] = frame["date"].dt.dayofweek
    frame = frame.dropna(subset=["appliances_next"])
    train, val, test, t1, t2 = time_masks(frame, "date")
    features = [column for column in ["Appliances", "T_out", "RH_out", "Windspeed", "hour", "dow"] if column in frame.columns]
    model, metrics, examples = regression_bundle(train, val, test, features, [], "appliances_next")
    metrics.update(
        {
            "task": "Next-hour appliance energy regression on a public reference house",
            "evaluation_domain": "uci_appliances_energy_prediction_belgium",
            "split": f"Time split. Train before {t1}, validation until {t2}, test after {t2}.",
            "limitation": "These metrics describe one house in Stambruges, Belgium (UCI Appliances Energy Prediction). They are not classroom measurements and must not be quoted as DPS Sushant Lok results.",
            "trained": True,
        }
    )
    dest = ROOT / "09_ClassSense" / "models"
    joblib.dump(model, dest / "reference_next_hour.joblib")
    (dest / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    examples.to_csv(ROOT / "09_ClassSense" / "outputs" / "predictions" / "reference_test_examples.csv", index=False)
    log("ok", "model-energy", f"{metrics['selected_model']} test MAE {metrics['test_mae']:.2f}")


def train_retail() -> None:
    path = ROOT / "16_ShopSmart" / "data" / "processed" / "reference_weekly_sales.csv"
    if not path.exists():
        return
    frame = pd.read_csv(path)
    frame["week"] = pd.to_datetime(frame["week"])
    frame = frame.sort_values("week")
    frame["units_next"] = frame["units"].shift(-1)
    frame["units_lag2"] = frame["units"].shift(1)
    frame["month"] = frame["week"].dt.month
    frame = frame.dropna(subset=["units_next", "units_lag2"])
    if len(frame) < 30:
        log("note", "model-retail", "too few weeks")
        return
    train, val, test, t1, t2 = time_masks(frame, "week")
    if min(len(train), len(val), len(test)) < 4:
        log("note", "model-retail", "split too small")
        return
    model, metrics, examples = regression_bundle(train, val, test, ["units", "units_lag2", "invoices", "month"], [], "units_next")
    metrics.update(
        {
            "task": "Next-week units regression on a public reference retailer",
            "evaluation_domain": "uci_online_retail_uk",
            "split": f"Time split. Train before {t1}, validation until {t2}, test after {t2}.",
            "limitation": "UCI Online Retail is a UK online gift retailer from 2010 to 2011. Metrics are not Gurugram shop results. Negative quantities were removed as returns before weekly totals were calculated. Stock-on-hand alerts need a local inventory file.",
            "trained": True,
        }
    )
    dest = ROOT / "16_ShopSmart" / "models"
    joblib.dump(model, dest / "reference_weekly_units.joblib")
    (dest / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    examples.to_csv(ROOT / "16_ShopSmart" / "outputs" / "predictions" / "reference_test_examples.csv", index=False)
    log("ok", "model-retail", f"{metrics['selected_model']} test MAE {metrics['test_mae']:.1f}")


def write_templates() -> None:
    templates = {
        "02_TrafficPulse": "date,time,location_name,sector,zone,latitude,longitude,vehicle_count,two_wheeler,three_wheeler,car,bus,truck,notes,data_origin\n",
        "03_TransitWise": "date,time,stop_name,route_name,boardings_observed,alightings_observed,notes,data_origin\n",
        "04_RoadCare_AI": "date,location_name,sector,zone,latitude,longitude,defect_type,severity,image_file,notes,data_origin\n",
        "05_RainRoute": "date,location_name,sector,zone,latitude,longitude,rainfall_mm_observed,waterlogging_observed,depth_description,drainage_issue,notes,data_origin\n",
        "06_JalTrack": "date,location_name,sector,zone,latitude,longitude,supply_hours,interruption_reported,notes,data_origin\n",
        "07_CleanGurugram": "date,location_name,sector,zone,latitude,longitude,waste_type,accumulation,collection_seen,image_file,notes,data_origin\n",
        "08_GreenMap_AI": "date,location_name,sector,zone,latitude,longitude,vegetation_type,condition,notes,data_origin\n",
        "09_ClassSense": "date,time,room,block,equipment,occupancy,units_kwh,timetable_period,notes,data_origin\n",
        "10_FoodWise": "date,meal,item,prepared_kg,served_kg,leftover_kg,students_present,notes,data_origin\n",
        "11_LibraryLens": "accession_number,title,authors,subjects,isbn,copies,copies_available,language,notes,data_origin\n",
        "12_AquaClass": "date,block,floor,litres,student_count,notes,data_origin\n",
        "13_BinSmart": "image_file,waste_category,notes,data_origin\n",
        "14_PlantPal": "image_file,plant_name,health_category,notes,data_origin\n",
        "15_DustWatch": "date,location_name,sector,zone,latitude,longitude,dust_severity,road_cleanliness,construction_nearby,cleaning_recorded,notes,data_origin\n",
        "16_ShopSmart": "date,product,category,units_sold,unit_price,stock_on_hand,notes,data_origin\n",
        "17_ParkPulse": "date,time_of_day,park_name,weekday_or_weekend,visitor_count,facility_note,maintenance_note,data_origin\n",
        "18_CivicVoice": "date,locality,sector,zone,latitude,longitude,category,complaint_text,status,notes,data_origin\n",
    }
    instructions = (
        "Student collection rules\n"
        "1. Record only what you observed or imported from a source you can name.\n"
        "2. Set data_origin to student_observation.\n"
        "3. Do not copy the sample file into collected data.\n"
        "4. Do not record names, phone numbers, or photographs of people.\n"
        "5. Leave latitude and longitude blank if you have not verified them.\n"
        "6. Keep this file's header unchanged so the application can read it.\n"
    )
    for folder, header in templates.items():
        dest = project_dir(folder)
        (dest / "data" / "sample" / "collection_template.csv").write_text(header, encoding="utf-8")
        (dest / "data" / "collected" / "README.txt").write_text(instructions, encoding="utf-8")
        collected = dest / "data" / "collected" / "observations.csv"
        if not collected.exists():
            collected.write_text(header, encoding="utf-8")
    # Projects that also need an empty collected file were created above.
    for folder in ("01_AirScope", "04_RoadCare_AI", "10_FoodWise", "12_AquaClass", "13_BinSmart", "14_PlantPal", "18_CivicVoice"):
        project_dir(folder)
    log("ok", "templates", f"{len(templates)} collection templates")


def write_research_register() -> None:
    summary = {
        "access_date": TODAY,
        "log": LOG,
        "cache_files": [],
    }
    for path in CACHE.glob("*"):
        if path.is_file():
            summary["cache_files"].append({"file": path.name, "bytes": path.stat().st_size, "sha256": sha256_file(path)})
    (ROOT / "tools" / "research_log.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("RESEARCH LOG WRITTEN", ROOT / "tools" / "research_log.json")


def main() -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    zones = geocode_zones()
    if zones.empty:
        raise SystemExit("Geocoding failed. No coordinates were invented.")
    zones.to_csv(CACHE / "sampling_zones.csv", index=False)
    for folder in (
        "01_AirScope",
        "02_TrafficPulse",
        "03_TransitWise",
        "05_RainRoute",
        "06_JalTrack",
        "07_CleanGurugram",
        "08_GreenMap_AI",
        "15_DustWatch",
        "17_ParkPulse",
    ):
        zones.to_csv(project_dir(folder) / "data" / "processed" / "sampling_zones.csv", index=False)
    fetch_open_meteo(zones)
    fetch_osm()
    fetch_catalogues()
    build_air_and_rain(zones)
    build_groundwater(zones)
    build_transit(zones)
    build_osm_projects(zones)
    build_books()
    unpack_reference_energy_and_retail()
    write_templates()
    train_air()
    train_rain()
    train_groundwater()
    train_transit()
    train_library()
    train_energy()
    train_retail()
    write_research_register()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()
        write_research_register()
        raise
