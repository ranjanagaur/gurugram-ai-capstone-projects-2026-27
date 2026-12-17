"""Check the 36 cover pages against the official logo file."""

import hashlib
from pathlib import Path

from docx import Document

ROOT = Path(__file__).resolve().parents[1]
from PIL import Image

LOGO_PATH = ROOT / "assets" / "DPS_Sushant_Lok_Official_Logo.jpg"
LOGO = LOGO_PATH.read_bytes()
DIGEST = hashlib.sha256(LOGO).hexdigest()
_image = Image.open(LOGO_PATH)
RATIO = _image.size[0] / _image.size[1]


def main() -> None:
    bad = []
    count = 0
    for folder in sorted(path for path in ROOT.iterdir() if path.is_dir() and path.name[:2].isdigit() and not path.name.startswith("99")):
        for name in ("01_Logbook_Cover_Page.docx", "03_Project_Report_Cover_Page.docx"):
            path = folder / "PRINT_READY_SUBMISSION" / name
            count += 1
            document = Document(path)
            text = "\n".join(paragraph.text for paragraph in document.paragraphs)
            text += "\n".join(cell.text for table in document.tables for row in table.rows for cell in row.cells)
            upper = text.upper()
            if "SUSHANT LOK, GURUGRAM" in upper or "DPS SUSHANT LOK" in upper:
                bad.append(f"heading still present {folder.name} {name}")
            if "DELHI PUBLIC SCHOOL\n" in text or text.startswith("DELHI PUBLIC SCHOOL"):
                bad.append(f"school heading {folder.name} {name}")
            if "Ms. Ranjana Gaur" not in text or "CBSE roll number" not in text or "2026–27" not in text:
                bad.append(f"missing field {folder.name} {name}")
            if "Space for the official school logo" in text:
                bad.append(f"placeholder {folder.name} {name}")
            blob = None
            for rel in document.part.rels.values():
                if "image" in rel.reltype:
                    blob = rel.target_part.blob
            if blob is None or hashlib.sha256(blob).hexdigest() != DIGEST:
                bad.append(f"logo bytes differ {folder.name} {name}")
            extents = document.element.xpath('.//*[local-name()="extent"]')
            if not extents:
                bad.append(f"no drawing {folder.name} {name}")
            else:
                got = int(extents[0].get("cx")) / int(extents[0].get("cy"))
                if abs(got - RATIO) / RATIO > 0.01:
                    bad.append(f"aspect {got:.4f} {folder.name} {name}")
            rolls = [row.cells[3].text.strip() for row in document.tables[-1].rows[1:]]
            if any(rolls):
                bad.append(f"roll filled {folder.name} {name}")
    print("covers", count, "problems", len(bad))
    for item in bad:
        print(item)


if __name__ == "__main__":
    main()
