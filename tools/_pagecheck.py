import subprocess
from pathlib import Path

from pypdf import PdfReader

soffice = r"C:\Program Files\LibreOffice\program\soffice.exe"
root = Path(__file__).resolve().parents[1] / "PRINT_READY_SUBMISSION"
for doc in sorted(root.glob("*/*_Logbook.docx")):
    subprocess.run(
        [soffice, "--headless", "--convert-to", "pdf", "--outdir", str(doc.parent), str(doc)],
        check=True,
        capture_output=True,
    )
    reader = PdfReader(str(doc.with_suffix(".pdf")))
    empty = []
    for index, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if len(text) < 140:
            empty.append(index)
    print(len(reader.pages), doc.parent.name, empty or "none")
