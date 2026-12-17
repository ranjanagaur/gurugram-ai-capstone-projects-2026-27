"""Replace the 36 cover pages with the official logo. Other print files stay."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from build_print_ready import LOGO, draw_cover, load_projects, new_document

OLD = "Official school logo: paste it into the framed space on the cover. Do not draw a replacement."
NEW = "Official school logo: already placed from assets/DPS_Sushant_Lok_Official_Logo.jpg. Do not replace or redraw it."


def main() -> None:
    if not LOGO.exists():
        raise SystemExit(f"Missing logo: {LOGO}")
    projects = load_projects()
    if len(projects) != 18:
        raise SystemExit(f"Expected 18 projects, found {len(projects)}")
    for project in projects:
        folder = project["folder"] / "PRINT_READY_SUBMISSION"
        logbook = new_document(False)
        draw_cover(logbook, project, False)
        logbook.save(folder / "01_Logbook_Cover_Page.docx")
        report = new_document(False)
        draw_cover(report, project, True)
        report.save(folder / "03_Project_Report_Cover_Page.docx")
        guide = folder / "PRINTING_GUIDELINES.txt"
        if guide.exists():
            text = guide.read_text(encoding="utf-8")
            if OLD in text:
                guide.write_text(text.replace(OLD, NEW), encoding="utf-8")
        print("covers", project["title"], len(project["students"]))


if __name__ == "__main__":
    main()
