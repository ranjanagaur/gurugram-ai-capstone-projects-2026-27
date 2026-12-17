"""Fetch OpenStreetMap centres from a server that answers, one layer at a time."""

import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "tools" / "cache"
CACHE.mkdir(parents=True, exist_ok=True)
URL = "https://overpass.openstreetmap.fr/api/interpreter"
HEADERS = {"User-Agent": "DPS-SushantLok-educational-capstone"}
BOXES = [
    (28.20, 76.60, 28.40, 76.95),
    (28.20, 76.95, 28.40, 77.16),
    (28.40, 76.60, 28.56, 76.95),
    (28.40, 76.95, 28.56, 77.16),
]
LAYERS = {
    "green": [
        'way["leisure"="park"]',
        'way["leisure"="garden"]',
        'way["landuse"="forest"]',
        'way["landuse"="grass"]',
        'way["natural"="wood"]',
    ],
    "waste": [
        'node["amenity"="waste_basket"]',
        'node["amenity"="waste_disposal"]',
        'node["amenity"="recycling"]',
    ],
    "construction": [
        'way["landuse"="construction"]',
    ],
    "roads": [
        'way["highway"="primary"]',
        'way["highway"="secondary"]',
        'way["highway"="trunk"]',
        'way["highway"="tertiary"]',
    ],
}


def run(query: str) -> list:
    response = requests.post(URL, data={"data": query}, headers=HEADERS, timeout=40)
    print(response.status_code, len(response.content), flush=True)
    response.raise_for_status()
    return response.json().get("elements", [])


def main() -> None:
    buckets = {name: [] for name in LAYERS}
    for south, west, north, east in BOXES:
        bbox = f"({south},{west},{north},{east})"
        for layer, selectors in LAYERS.items():
            for selector in selectors:
                query = f"[out:json][timeout:25];{selector}{bbox};out center tags;"
                try:
                    elements = run(query)
                except Exception as exc:
                    print("fail", layer, selector, exc, flush=True)
                    time.sleep(1)
                    continue
                print("ok", layer, selector, bbox, len(elements), flush=True)
                for element in elements:
                    center = element.get("center") or {}
                    lat = center.get("lat", element.get("lat"))
                    lon = center.get("lon", element.get("lon"))
                    if lat is None:
                        continue
                    tags = element.get("tags") or {}
                    buckets[layer].append({
                        "osm_type": element.get("type"),
                        "osm_id": element.get("id"),
                        "name": tags.get("name"),
                        "green_class": tags.get("leisure") or tags.get("landuse") or tags.get("natural"),
                        "leisure": tags.get("leisure"),
                        "landuse": tags.get("landuse"),
                        "natural": tags.get("natural"),
                        "amenity": tags.get("amenity"),
                        "recycling_type": tags.get("recycling_type"),
                        "construction": tags.get("construction"),
                        "highway": tags.get("highway"),
                        "lanes": tags.get("lanes"),
                        "maxspeed": tags.get("maxspeed"),
                        "surface": tags.get("surface"),
                        "latitude": lat,
                        "longitude": lon,
                        "area_m2": None,
                        "source": "OpenStreetMap Overpass",
                    })
                time.sleep(0.4)
    names = {"green": "osm_green.csv", "waste": "osm_waste.csv", "construction": "osm_construction.csv", "roads": "osm_roads.csv"}
    for layer, filename in names.items():
        frame = pd.DataFrame(buckets[layer])
        if not frame.empty:
            frame = frame.drop_duplicates(["osm_type", "osm_id"])
        frame.to_csv(CACHE / filename, index=False)
        print("wrote", filename, len(frame), flush=True)


if __name__ == "__main__":
    main()
