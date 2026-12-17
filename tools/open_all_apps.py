"""Start the 18 Gurugram apps on localhost ports 8601-8618."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APPS = [
    "01_AirScope",
    "02_TrafficPulse",
    "03_TransitWise",
    "04_RoadCare_AI",
    "05_RainRoute",
    "06_JalTrack",
    "07_CleanGurugram",
    "08_GreenMap_AI",
    "09_ClassSense",
    "10_FoodWise",
    "11_LibraryLens",
    "12_AquaClass",
    "13_BinSmart",
    "14_PlantPal",
    "15_DustWatch",
    "16_ShopSmart",
    "17_ParkPulse",
    "18_CivicVoice",
]


def main() -> None:
    for index, folder in enumerate(APPS):
        port = 8601 + index
        subprocess.Popen(
            [
                sys.executable,
                "-m",
                "streamlit",
                "run",
                "app.py",
                "--server.port",
                str(port),
                "--server.address",
                "127.0.0.1",
                "--server.headless",
                "true",
                "--browser.gatherUsageStats",
                "false",
            ],
            cwd=ROOT / folder,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        print(f"http://127.0.0.1:{port}  {folder}", flush=True)


if __name__ == "__main__":
    main()
