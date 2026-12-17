"""Copy shared modules into each project and point app.py at the 12-menu interface."""

from __future__ import annotations

import ast
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAPSTONE = ROOT / "shared_resources" / "capstone"
APP = '''import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.product import main

main()
'''


def projects() -> list[Path]:
    found = []
    for path in ROOT.iterdir():
        if path.is_dir() and path.name[:2].isdigit() and not path.name.startswith("99"):
            found.append(path)
    return sorted(found)


def main() -> None:
    copied = ["shell.py", "vision.py", "samples.py"]
    registry = []
    for project in projects():
        source = project / "src"
        for name in copied:
            shutil.copy(CAPSTONE / name, source / name)
        if project.name.startswith("18_"):
            shutil.copy(CAPSTONE / "civic_nlp.py", source / "civic_nlp.py")
        (project / "app.py").write_text(APP, encoding="utf-8")
        product = (source / "product.py").read_text(encoding="utf-8")
        menus = None
        for node in ast.parse(product).body:
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id == "MENUS" and isinstance(node.value, ast.List):
                        menus = [element.value for element in node.value.elts]
        registry.append(
            {
                "folder": project.name,
                "menus": menus or [],
                "menu_count": len(menus or []),
                "entry": "streamlit run app.py",
            }
        )
    out = ROOT / "project_registry"
    out.mkdir(exist_ok=True)
    (out / "projects.json").write_text(json.dumps(registry, indent=2), encoding="utf-8")
    print(f"wired {len(registry)} projects")
    short = [item["folder"] for item in registry if item["menu_count"] != 12]
    if short:
        raise SystemExit(f"menus not 12: {short}")


if __name__ == "__main__":
    main()
