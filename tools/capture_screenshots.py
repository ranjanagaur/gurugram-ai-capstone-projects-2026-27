"""Open each application and save a real overview screenshot."""

import socket
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def wait_for_port(port: int, timeout: float = 40) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        with socket.socket() as sock:
            sock.settimeout(1)
            if sock.connect_ex(("127.0.0.1", port)) == 0:
                return True
        time.sleep(0.4)
    return False


def main() -> None:
    folders = sorted(path for path in ROOT.iterdir() if path.is_dir() and path.name[:2].isdigit() and not path.name.startswith("99"))
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=r"C:\Users\Ranjana Gaur\AppData\Local\Temp\cursor-sandbox-cache\e15905630faeb027f150444af6994088\playwright\chromium-1255\chrome-win64\chrome.exe",
            headless=True,
        )
        for index, folder in enumerate(folders):
            port = 8740 + index
            process = subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    "streamlit",
                    "run",
                    "app.py",
                    "--server.headless",
                    "true",
                    "--server.port",
                    str(port),
                    "--server.address",
                    "127.0.0.1",
                    "--browser.gatherUsageStats",
                    "false",
                ],
                cwd=folder,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            page = browser.new_page(viewport={"width": 1440, "height": 900})
            try:
                if not wait_for_port(port):
                    raise RuntimeError(f"port {port} did not open")
                page.goto(f"http://127.0.0.1:{port}", wait_until="domcontentloaded", timeout=90000)
                page.wait_for_timeout(4500)
                target = folder / "outputs" / "screenshots" / "overview.png"
                target.parent.mkdir(parents=True, exist_ok=True)
                page.screenshot(path=str(target))
                print("shot", folder.name, target.stat().st_size, flush=True)
            except Exception as exc:
                print("fail", folder.name, exc, flush=True)
            finally:
                process.kill()
                page.close()
                time.sleep(0.8)
        browser.close()


if __name__ == "__main__":
    main()
