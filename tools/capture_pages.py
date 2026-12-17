"""Open each studio and save a screenshot of every menu page."""

import json
import re
import socket
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
DEST = Path(r"C:\Users\Ranjana Gaur\Downloads\final grade XII projects\ranjana-gaur-portfolio\images\studios")
SLUGS = {
    "01_AirScope": "airscope",
    "02_TrafficPulse": "trafficpulse",
    "03_TransitWise": "transitwise",
    "04_RoadCare_AI": "roadcare",
    "05_RainRoute": "rainroute",
    "06_JalTrack": "jaltrack",
    "07_CleanGurugram": "cleangurugram",
    "08_GreenMap_AI": "greenmap",
    "09_ClassSense": "classsense",
    "10_FoodWise": "foodwise",
    "11_LibraryLens": "librarylens",
    "12_AquaClass": "aquaclass",
    "13_BinSmart": "binsmart",
    "14_PlantPal": "plantpal",
    "15_DustWatch": "dustwatch",
    "16_ShopSmart": "shopsmart",
    "17_ParkPulse": "parkpulse",
    "18_CivicVoice": "civicvoice",
}


def wait_for_port(port: int, timeout: float = 50) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        with socket.socket() as sock:
            sock.settimeout(1)
            if sock.connect_ex(("127.0.0.1", port)) == 0:
                return True
        time.sleep(0.4)
    return False


def slug_label(text: str) -> str:
    cleaned = re.sub(r"[^a-z0-9]+", "-", text.strip().lower()).strip("-")
    return cleaned or "page"


def main() -> None:
    only = sys.argv[1] if len(sys.argv) > 1 else None
    folders = [
        path for path in sorted(ROOT.iterdir())
        if path.is_dir() and path.name in SLUGS and (only is None or only in path.name)
    ]
    catalog = {}
    manifest = DEST / "index.json"
    if manifest.exists():
        catalog = json.loads(manifest.read_text(encoding="utf-8"))
    with sync_playwright() as playwright:
        browser = None
        for channel in ("chrome", "msedge"):
            try:
                browser = playwright.chromium.launch(channel=channel, headless=True)
                print("browser", channel, flush=True)
                break
            except Exception as exc:
                print("skip", channel, exc, flush=True)
        if browser is None:
            raise SystemExit("No Chrome or Edge browser was available for screenshots.")
        for index, folder in enumerate(folders):
            slug = SLUGS[folder.name]
            if not only and slug in catalog and any((DEST / slug).glob("*.jpg")):
                print("keep", slug, flush=True)
                continue
            port = 8766 + index
            process = subprocess.Popen(
                [
                    sys.executable, "-m", "streamlit", "run", "app.py",
                    "--server.headless", "true",
                    "--server.port", str(port),
                    "--server.address", "127.0.0.1",
                    "--browser.gatherUsageStats", "false",
                ],
                cwd=folder,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            page = browser.new_page(viewport={"width": 1440, "height": 900})
            pages = []
            try:
                if not wait_for_port(port):
                    raise RuntimeError(f"port {port} did not open")
                page.goto(f"http://127.0.0.1:{port}", wait_until="domcontentloaded", timeout=90000)
                deadline = time.time() + 24
                previous = None
                stable = 0
                while time.time() < deadline:
                    current = tuple(
                        label.strip()
                        for label in page.locator('[role="radiogroup"] label').all_inner_texts()
                        if label.strip()
                    )
                    if current and current == previous:
                        stable += 1
                        if stable >= 2:
                            break
                    else:
                        stable = 0
                        previous = current
                    page.wait_for_timeout(700)
                labels = list(previous or [])
                labels = [label.strip() for label in labels if label.strip()]
                seen = []
                for label in labels:
                    if label not in seen:
                        seen.append(label)
                out_dir = DEST / slug
                out_dir.mkdir(parents=True, exist_ok=True)
                if not seen:
                    seen = ["Overview"]
                for number, label in enumerate(seen, start=1):
                    if number > 1 or label != seen[0]:
                        exact = re.compile(rf"^\s*{re.escape(label)}\s*$")
                        page.locator('[role="radiogroup"] label').filter(has_text=exact).first.click()
                        page.wait_for_timeout(2500)
                    file_name = f"{number:02d}-{slug_label(label)}.jpg"
                    target = out_dir / file_name
                    page.screenshot(path=str(target), type="jpeg", quality=72)
                    pages.append({"file": f"images/studios/{slug}/{file_name}", "label": label})
                    print("shot", slug, label, target.stat().st_size, flush=True)
                catalog[slug] = pages
                manifest.write_text(json.dumps(catalog, indent=2), encoding="utf-8")
            except Exception as exc:
                print("fail", folder.name, exc, flush=True)
            finally:
                process.kill()
                page.close()
                time.sleep(0.4)
        browser.close()


if __name__ == "__main__":
    main()
