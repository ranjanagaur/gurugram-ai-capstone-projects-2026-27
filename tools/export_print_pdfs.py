"""Export the print Word files to PDF from a local copy, then merge cover plus body."""

from __future__ import annotations

import shutil
import time
from pathlib import Path

import win32com.client
from pypdf import PdfReader, PdfWriter

ROOT = Path(__file__).resolve().parents[1]
WORK = Path.home() / "AppData" / "Local" / "Temp" / f"gurugram_print_export_{int(time.time())}"
PAIRS = (
    ("01_Logbook_Cover_Page.docx", "02_Project_Logbook.docx", "05_Logbook_Print_Ready.pdf"),
    ("03_Project_Report_Cover_Page.docx", "04_Detailed_Project_Report.docx", "06_Project_Report_Print_Ready.pdf"),
)


def projects():
    for folder in sorted(ROOT.iterdir()):
        if folder.is_dir() and folder.name[:2].isdigit() and not folder.name.startswith("99"):
            yield folder


def main() -> None:
    if WORK.exists():
        shutil.rmtree(WORK, ignore_errors=True)
    WORK.mkdir(parents=True)
    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        for folder in projects():
            print_dir = folder / "PRINT_READY_SUBMISSION"
            for left, right, final_name in PAIRS:
                exported = []
                for name in (left, right):
                    source = print_dir / name
                    local = WORK / f"{folder.name}_{name}"
                    pdf = local.with_suffix(".pdf")
                    shutil.copyfile(source, local)
                    started = time.perf_counter()
                    document = word.Documents.Open(FileName=str(local))
                    updated = False
                    if int(document.TablesOfContents.Count):
                        document.TablesOfContents(1).Update()
                        document.Save()
                        updated = True
                    document.ExportAsFixedFormat(str(pdf), 17)
                    document.Close(0)
                    if updated:
                        shutil.copyfile(local, source)
                    exported.append(pdf)
                    print(f"{folder.name} {name} {time.perf_counter() - started:.1f}s", flush=True)
                writer = PdfWriter()
                for pdf in exported:
                    reader = PdfReader(str(pdf))
                    for page in reader.pages:
                        writer.add_page(page)
                destination = print_dir / final_name
                with destination.open("wb") as handle:
                    writer.write(handle)
                print(f"wrote {destination.name} pages {len(PdfReader(str(destination)).pages)}", flush=True)
    finally:
        word.Quit()


if __name__ == "__main__":
    main()
