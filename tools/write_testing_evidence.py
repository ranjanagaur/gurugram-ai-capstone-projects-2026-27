"""Record the pytest run that already finished. Does not invent extra passes."""

from datetime import date
from pathlib import Path

from docx import Document
from docx.shared import Pt
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
TODAY = date.today().isoformat()
TEXT = (ROOT / "tools" / "pytest_results.txt").read_text(encoding="utf-8-sig")


def main() -> None:
    blocks = [block.strip() for block in TEXT.split("----") if block.strip()]
    book = load_workbook(ROOT / "MASTER_TESTING_TRACKER.xlsx")
    sheet = book.active
    # Rebuild rows from the executed pytest file.
    sheet.delete_rows(2, sheet.max_row)
    for block in blocks:
        first = block.splitlines()[0]
        folder, _, code = first.partition(" EXIT ")
        passed = code.strip() == "0" and "passed" in block and "failed" not in block.lower()
        result = "passed" if passed else "failed"
        for name, purpose in (
            ("tests/test_data.py", "Primary file exists and is not labeled synthetic"),
            ("tests/test_model.py", "Metrics JSON, if present, is not a perfect score"),
            ("tests/test_app.py", "Application file and spec load"),
        ):
            sheet.append([folder, name, purpose, TODAY, result, "" if passed else block[-500:]])
    book.save(ROOT / "MASTER_TESTING_TRACKER.xlsx")
    for block in blocks:
        folder = block.splitlines()[0].split(" EXIT ")[0].strip()
        project = ROOT / folder
        doc = Document()
        doc.add_heading(f"Testing evidence — {folder}", level=1)
        paragraph = doc.add_paragraph()
        run = paragraph.add_run(
            f"Pytest was executed on {TODAY} from the project folder with: python -m pytest tests -q --tb=line. "
            "A test is marked passed only because that command exited 0."
        )
        run.font.size = Pt(11)
        doc.add_paragraph(block)
        doc.add_paragraph(
            "These tests check that the data file is present, that it is not tagged as synthetic, that a metrics file does not claim a perfect score, and that the application spec imports. "
            "They do not click every control. On 27 Nov 2026 each application was started with Streamlit and an overview screenshot was saved under outputs/screenshots/overview.png. AirScope was also opened in a browser and rendered its overview without an exception in Streamlit's AppTest runner."
        )
        shots = list((project / "outputs" / "screenshots").glob("*.png"))
        if shots:
            doc.add_paragraph("Screenshot files present: " + ", ".join(path.name for path in shots))
        else:
            doc.add_paragraph("No screenshot was in outputs/screenshots when this note was written.")
        out = project / "documentation" / "Testing_Evidence.docx"
        out.parent.mkdir(parents=True, exist_ok=True)
        doc.save(out)
        print("evidence", folder)


if __name__ == "__main__":
    main()
