"""Clearly labelled demonstration tables.

These frames are not Gurugram measurements. Each row carries data_origin
and dataset_label so the screen can say what the numbers are.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

TRAFFIC_LABEL = (
    "Demonstration hourly profile for the analytics screens. "
    "These are not counted vehicles and not a GMDA or ITMS feed."
)
CLASSROOM_LABEL = "Synthetic classroom exercise. Not a DPS meter and not the Belgian reference house."
CANTEEN_LABEL = "Sample canteen exercise. These are not school canteen sales."
AQUA_LABEL = "Synthetic building exercise. Not a school water meter."
SHOP_LABEL = "Sample inventory exercise. Not a Gurugram shop stock count."


def publish(relative: str, frame: pd.DataFrame) -> pd.DataFrame:
    path = ROOT / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        frame.to_csv(path, index=False)
    return pd.read_csv(path)


def traffic_demonstration() -> pd.DataFrame:
    cached = ROOT / "data" / "sample" / "demonstration_traffic.csv"
    if cached.exists():
        frame = pd.read_csv(cached)
        frame["when"] = pd.to_datetime(frame["when"])
        return frame
    rng = np.random.default_rng(42)
    roads = [
        ("MG Road", "Central Gurugram", 80),
        ("Golf Course Road", "Golf Course Road corridor", 110),
        ("Cyber Hub approach", "Golf Course Road corridor", 140),
        ("Sohna Road", "Sohna Road", 100),
        ("Dwarka Expressway", "Dwarka Expressway corridor", 90),
        ("Udyog Vihar road", "Old Gurugram", 70),
        ("SPR", "Southern Gurugram", 85),
        ("IMT Manesar link", "Manesar and industrial areas", 60),
    ]
    rows = []
    start = pd.Timestamp("2026-01-05")
    for day in range(14):
        for hour in range(24):
            peak = 1.0
            if hour in {8, 9, 18, 19}:
                peak = 2.2
            elif hour in {7, 10, 17, 20}:
                peak = 1.6
            elif hour < 6:
                peak = 0.25
            weekend = 0.72 if (start + pd.Timedelta(days=day)).dayofweek >= 5 else 1.0
            for name, zone, base in roads:
                count = int(max(0, rng.normal(base * peak * weekend, base * 0.08)))
                rows.append(
                    {
                        "when": start + pd.Timedelta(days=day, hours=hour),
                        "road": name,
                        "zone": zone,
                        "vehicle_count": count,
                        "data_origin": "classroom_demonstration_not_counted",
                        "dataset_label": TRAFFIC_LABEL,
                    }
                )
    frame = pd.DataFrame(rows)
    publish("data/sample/demonstration_traffic.csv", frame)
    frame["when"] = pd.to_datetime(frame["when"])
    return frame


def classroom_demonstration() -> pd.DataFrame:
    cached = ROOT / "data" / "sample" / "synthetic_classrooms.csv"
    if cached.exists():
        frame = pd.read_csv(cached)
        frame["date"] = pd.to_datetime(frame["date"])
        return frame
    rng = np.random.default_rng(11)
    rooms = [
        ("XII-A", "Academic block", 8.5, 70),
        ("XII-B", "Academic block", 7.2, 64),
        ("Physics lab", "Science block", 14.0, 40),
        ("Computer lab", "Science block", 18.0, 36),
        ("Library hall", "Library block", 11.0, 25),
        ("Activity room", "Activity block", 6.0, 20),
    ]
    rows = []
    start = pd.Timestamp("2026-07-01")
    for day in range(40):
        stamp = start + pd.Timedelta(days=day)
        if stamp.dayofweek >= 5:
            continue
        for room, building, base_kwh, base_occ in rooms:
            hot = 1.15 if stamp.month in {5, 6} else 1.0
            rows.append(
                {
                    "date": stamp,
                    "classroom": room,
                    "building": building,
                    "kwh": round(float(rng.normal(base_kwh * hot, base_kwh * 0.08)), 2),
                    "occupancy_percent": int(np.clip(rng.normal(base_occ, 8), 0, 100)),
                    "equipment_hours": round(float(np.clip(rng.normal(5.5, 0.6), 0, 10)), 1),
                    "data_origin": "synthetic_demonstration_not_school_meter",
                    "dataset_label": CLASSROOM_LABEL,
                }
            )
    frame = pd.DataFrame(rows)
    publish("data/sample/synthetic_classrooms.csv", frame)
    frame["date"] = pd.to_datetime(frame["date"])
    return frame


def canteen_demonstration() -> dict[str, pd.DataFrame]:
    menu_path = ROOT / "data" / "sample" / "sample_menu.csv"
    sales_path = ROOT / "data" / "sample" / "sample_consumption.csv"
    stock_path = ROOT / "data" / "sample" / "sample_inventory.csv"
    if menu_path.exists() and sales_path.exists() and stock_path.exists():
        menu = pd.read_csv(menu_path)
        sales = pd.read_csv(sales_path)
        sales["day"] = pd.to_datetime(sales["day"])
        stock = pd.read_csv(stock_path)
        return {"menu": menu, "sales": sales, "inventory": stock}
    menu = pd.DataFrame(
        [
            {"item": "Rajma rice", "meal": "Lunch", "veg": "yes"},
            {"item": "Chole bhature", "meal": "Lunch", "veg": "yes"},
            {"item": "Idli sambar", "meal": "Breakfast", "veg": "yes"},
            {"item": "Paneer wrap", "meal": "Lunch", "veg": "yes"},
            {"item": "Fruit bowl", "meal": "Snack", "veg": "yes"},
            {"item": "Veg pulao", "meal": "Lunch", "veg": "yes"},
        ]
    )
    menu["data_origin"] = "sample_canteen_not_school_sales"
    menu["dataset_label"] = CANTEEN_LABEL
    rng = np.random.default_rng(5)
    rows = []
    start = pd.Timestamp("2026-08-03")
    for day in range(24):
        stamp = start + pd.Timedelta(days=day)
        if stamp.dayofweek >= 5:
            continue
        for item in menu["item"]:
            prepared = int(rng.integers(40, 90))
            served = int(min(prepared, rng.normal(prepared * 0.82, 6)))
            rows.append(
                {
                    "day": stamp,
                    "item": item,
                    "prepared": prepared,
                    "served": max(served, 0),
                    "waste_portions": max(prepared - max(served, 0), 0),
                    "data_origin": "sample_canteen_not_school_sales",
                    "dataset_label": CANTEEN_LABEL,
                }
            )
    sales = pd.DataFrame(rows)
    inventory = pd.DataFrame(
        [
            {"item": "Rice", "unit": "kg", "stock": 18, "reorder_at": 10},
            {"item": "Atta", "unit": "kg", "stock": 8, "reorder_at": 12},
            {"item": "Paneer", "unit": "kg", "stock": 4, "reorder_at": 3},
            {"item": "Fruit", "unit": "kg", "stock": 6, "reorder_at": 4},
            {"item": "Oil", "unit": "litre", "stock": 5, "reorder_at": 4},
            {"item": "Pulses", "unit": "kg", "stock": 14, "reorder_at": 8},
        ]
    )
    inventory["data_origin"] = "sample_canteen_not_school_sales"
    inventory["dataset_label"] = CANTEEN_LABEL
    publish("data/sample/sample_menu.csv", menu)
    publish("data/sample/sample_consumption.csv", sales)
    publish("data/sample/sample_inventory.csv", inventory)
    sales["day"] = pd.to_datetime(sales["day"])
    return {"menu": menu, "sales": sales, "inventory": inventory}


def aqua_demonstration() -> pd.DataFrame:
    cached = ROOT / "data" / "sample" / "synthetic_water.csv"
    if cached.exists():
        frame = pd.read_csv(cached)
        frame["date"] = pd.to_datetime(frame["date"])
        return frame
    rng = np.random.default_rng(9)
    rows = []
    start = pd.Timestamp("2026-06-01")
    buildings = ["Academic block", "Science block", "Activity block"]
    for day in range(50):
        stamp = start + pd.Timedelta(days=day)
        for building in buildings:
            for floor in range(4):
                base = 800 if building == "Science block" else 500
                liters = float(rng.normal(base + floor * 20, 40))
                if building == "Science block" and floor == 2 and day >= 45:
                    liters += 700
                rows.append(
                    {
                        "date": stamp,
                        "building": building,
                        "floor": floor,
                        "liters": round(max(liters, 0), 1),
                        "data_origin": "synthetic_demonstration_not_a_meter",
                        "dataset_label": AQUA_LABEL,
                    }
                )
    frame = pd.DataFrame(rows)
    publish("data/sample/synthetic_water.csv", frame)
    frame["date"] = pd.to_datetime(frame["date"])
    return frame


def shop_inventory() -> pd.DataFrame:
    cached = ROOT / "data" / "sample" / "sample_inventory.csv"
    if cached.exists():
        return pd.read_csv(cached)
    frame = pd.DataFrame(
        [
            {"sku": "NB-01", "product": "Notebook", "category": "Stationery", "stock": 40, "reorder_at": 15, "price": 45, "season": "Term start"},
            {"sku": "PN-02", "product": "Pen", "category": "Stationery", "stock": 12, "reorder_at": 20, "price": 10, "season": "All year"},
            {"sku": "WB-03", "product": "Water bottle", "category": "Daily", "stock": 8, "reorder_at": 10, "price": 180, "season": "Summer"},
            {"sku": "UM-04", "product": "Umbrella", "category": "Seasonal", "stock": 6, "reorder_at": 5, "price": 250, "season": "Monsoon"},
            {"sku": "SC-05", "product": "Geometry box", "category": "Stationery", "stock": 22, "reorder_at": 8, "price": 120, "season": "Term start"},
            {"sku": "JK-06", "product": "Jacket", "category": "Apparel", "stock": 4, "reorder_at": 6, "price": 900, "season": "Winter"},
        ]
    )
    frame["data_origin"] = "sample_inventory_not_a_gurugram_shop"
    frame["dataset_label"] = SHOP_LABEL
    return publish("data/sample/sample_inventory.csv", frame)
