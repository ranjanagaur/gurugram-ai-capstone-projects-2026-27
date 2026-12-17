"""Join each cover PDF with its body PDF, in that order."""

from pathlib import Path

from pypdf import PdfReader, PdfWriter

ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT / "tools" / "_pdf_build"


def merge(folder: Path, cover: str, body: str, destination: Path) -> int:
    writer = PdfWriter()
    for name in (cover, body):
        reader = PdfReader(folder / name)
        for page in reader.pages:
            writer.add_page(page)
    with destination.open("wb") as handle:
        writer.write(handle)
    return len(writer.pages)


def main() -> None:
    if not PARTS.exists():
        raise SystemExit("PDF parts are not ready")
    for folder in sorted(path for path in PARTS.iterdir() if path.is_dir()):
        target = ROOT / folder.name / "PRINT_READY_SUBMISSION"
        log_pages = merge(
            folder,
            "01_Logbook_Cover_Page.pdf",
            "02_Project_Logbook.pdf",
            target / "05_Logbook_Print_Ready.pdf",
        )
        report_pages = merge(
            folder,
            "03_Project_Report_Cover_Page.pdf",
            "04_Detailed_Project_Report.pdf",
            target / "06_Project_Report_Print_Ready.pdf",
        )
        print(folder.name, "logbook", log_pages, "report", report_pages)


if __name__ == "__main__":
    main()
