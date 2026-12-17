"""Print-ready hard-copy folders for the 18 Gurugram AI capstones.

Each PRINT_READY_SUBMISSION folder is built from that project's spec, data
file, metrics, screenshot and testing note. Roll numbers, signatures,
contribution confirmations and the school logo are left open.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
LOGO = ROOT / "assets" / "DPS_Sushant_Lok_Official_Logo.jpg"
ASSIGNMENT = pd.read_excel(ROOT / "STUDENT_GROUP_ASSIGNMENT.xlsx", sheet_name="Students")
TODAY = "27 November 2026"
GREEN = "005330"
DEEP = "003922"
GOLD = "CFA32B"
MINT = "E7F1E0"
INK = "1E1E1E"

SNIPPETS = {
    "01": ("tools/build_data_and_models.py", 931, 954, "Building the next-day PM2.5 target"),
    "02": ("tools/build_data_and_models.py", 792, 799, "Saving major-road centres"),
    "03": ("tools/build_data_and_models.py", 1029, 1055, "Training the scheduled-trip model"),
    "04": ("04_RoadCare_AI/src/extra.py", 6, 29, "Measuring a photograph without naming a pothole"),
    "05": ("tools/build_data_and_models.py", 958, 986, "Training the next-day rainfall model"),
    "06": ("tools/build_data_and_models.py", 990, 1020, "Training the groundwater-level model"),
    "07": ("tools/build_data_and_models.py", 778, 784, "Saving mapped waste amenities"),
    "08": ("tools/build_data_and_models.py", 767, 777, "Saving vegetation centres and the park subset"),
    "09": ("tools/build_data_and_models.py", 1118, 1144, "Training the reference-house energy model"),
    "10": ("10_FoodWise/src/kit.py", 415, 445, "Saving a canteen observation the group types in"),
    "11": ("tools/build_data_and_models.py", 1063, 1090, "Fitting TF-IDF on training works only"),
    "12": ("12_AquaClass/src/kit.py", 415, 445, "Saving a water reading the group types in"),
    "13": ("13_BinSmart/src/extra.py", 1, 29, "Measuring a photograph without assigning a material"),
    "14": ("14_PlantPal/src/extra.py", 1, 29, "Measuring a photograph without naming a disease"),
    "15": ("tools/build_data_and_models.py", 785, 791, "Saving construction-land-use centres"),
    "16": ("tools/build_data_and_models.py", 1148, 1175, "Training the reference weekly-sales model"),
    "17": ("tools/build_data_and_models.py", 773, 777, "Saving park and garden centres"),
    "18": ("18_CivicVoice/src/extra.py", 1, 30, "Matching a complaint against a fixed word list"),
}


def rgb(value: str) -> RGBColor:
    return RGBColor.from_string(value)


def shade(cell, colour: str) -> None:
    props = cell._tc.get_or_add_tcPr()
    fill = OxmlElement("w:shd")
    fill.set(qn("w:fill"), colour)
    fill.set(qn("w:val"), "clear")
    props.append(fill)


def borders(table, colour: str, size: str = "8") -> None:
    properties = table._tbl.tblPr
    box = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        line = OxmlElement(f"w:{edge}")
        line.set(qn("w:val"), "single")
        line.set(qn("w:sz"), size)
        line.set(qn("w:space"), "0")
        line.set(qn("w:color"), colour)
        box.append(line)
    properties.append(box)
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    properties.append(layout)


def set_width(table, widths: list[float]) -> None:
    table.autofit = False
    table.allow_autofit = False
    grid = table._tbl.tblPr
    total = OxmlElement("w:tblW")
    total.set(qn("w:w"), str(int(sum(widths) * 567)))
    total.set(qn("w:type"), "dxa")
    grid.append(total)
    for row in table.rows:
        for index, cell in enumerate(row.cells):
            cell.width = Cm(widths[index])


def page_borders(section) -> None:
    borders_element = OxmlElement("w:pgBorders")
    borders_element.set(qn("w:offsetFrom"), "page")
    for edge in ("top", "left", "bottom", "right"):
        line = OxmlElement(f"w:{edge}")
        line.set(qn("w:val"), "single")
        line.set(qn("w:sz"), "18")
        line.set(qn("w:space"), "10")
        line.set(qn("w:color"), GREEN)
        borders_element.append(line)
    section._sectPr.append(borders_element)


def add_page_field(paragraph) -> None:
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(end)
    run.font.size = Pt(9)
    run.font.name = "Calibri"


def add_toc(paragraph) -> None:
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = r' TOC \o "1-2" \h \z \u '
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(separate)
    shown = paragraph.add_run("Contents update when this document is opened in Word.")
    shown.font.name = "Calibri"
    shown.font.size = Pt(11)
    close = paragraph.add_run()
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    close._r.append(end)


def enable_field_update(document: Document) -> None:
    settings = document.settings.element
    update = OxmlElement("w:updateFields")
    update.set(qn("w:val"), "true")
    settings.append(update)


def write_run(paragraph, text: str, size: int, colour: str, font: str, bold: bool = False) -> None:
    run = paragraph.add_run(text)
    run.bold = bold
    run.font.size = Pt(size)
    run.font.name = font
    run.font.color.rgb = rgb(colour)
    fonts = run._element.get_or_add_rPr()
    face = fonts.find(qn("w:rFonts"))
    if face is None:
        face = OxmlElement("w:rFonts")
        fonts.append(face)
    face.set(qn("w:ascii"), font)
    face.set(qn("w:hAnsi"), font)


def cover_line(document: Document, text: str, size: int, colour: str, before: int = 0, after: int = 0, font: str = "Georgia") -> None:
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(before)
    paragraph.paragraph_format.space_after = Pt(after)
    paragraph.paragraph_format.line_spacing = 1.0
    write_run(paragraph, text, size, colour, font, True)


def put_cell(cell, text: str, size: int = 11, bold: bool = False, colour: str = INK, fill: str | None = None, centre: bool = False, font: str = "Calibri") -> None:
    cell.text = ""
    paragraph = cell.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER if centre else WD_ALIGN_PARAGRAPH.LEFT
    paragraph.paragraph_format.space_before = Pt(1)
    paragraph.paragraph_format.space_after = Pt(1)
    write_run(paragraph, text, size, colour, font, bold)
    if fill:
        shade(cell, fill)


def new_document(binding: bool = True) -> Document:
    document = Document()
    section = document.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(1.6)
    section.bottom_margin = Cm(1.6)
    section.left_margin = Cm(2.2 if binding else 1.6)
    section.right_margin = Cm(1.6)
    section.header_distance = Cm(0.6)
    section.footer_distance = Cm(0.6)
    normal = document.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.font.color.rgb = rgb(INK)
    normal.paragraph_format.space_after = Pt(8)
    normal.paragraph_format.line_spacing = 1.15
    for style_name, size, colour in (("Heading 1", 16, DEEP), ("Heading 2", 14, GREEN)):
        style = document.styles[style_name]
        style.font.name = "Calibri"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = rgb(colour)
        style.paragraph_format.space_before = Pt(12)
        style.paragraph_format.space_after = Pt(4)
        style.paragraph_format.line_spacing = 1.15
    return document


def header_footer(document: Document, project: dict) -> None:
    header = document.sections[0].header.paragraphs[0]
    header.text = ""
    write_run(header, f"DPS Sushant Lok  |  {project['title']}  |  Group {project['group']}", 9, GREEN, "Calibri")
    footer = document.sections[0].footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.LEFT
    footer.text = ""
    write_run(footer, "AI Capstone 2026–27   ·   A4 portrait   ·   Page ", 9, GREEN, "Calibri")
    add_page_field(footer)


def body(document: Document, text: str) -> None:
    paragraph = document.add_paragraph()
    paragraph.paragraph_format.space_after = Pt(8)
    paragraph.paragraph_format.line_spacing = 1.15
    write_run(paragraph, text, 11, INK, "Calibri")


def bullets(document: Document, items: list[str]) -> None:
    for item in items:
        paragraph = document.add_paragraph(style="List Bullet")
        paragraph.clear()
        paragraph.paragraph_format.space_after = Pt(3)
        write_run(paragraph, item, 11, INK, "Calibri")


def heading(document: Document, text: str, level: int = 1) -> None:
    paragraph = document.add_heading(text, level=level)
    for run in paragraph.runs:
        run.font.color.rgb = rgb(DEEP if level == 1 else GREEN)
        run.font.name = "Calibri"


def add_table(document: Document, headers: list[str], rows: list[list[str]], widths: list[float]) -> None:
    table = document.add_table(rows=1 + len(rows), cols=len(headers))
    borders(table, GREEN)
    set_width(table, widths)
    for index, header in enumerate(headers):
        put_cell(table.rows[0].cells[index], header, 10, True, "FFFFFF", DEEP, True, "Calibri")
    for row_index, row in enumerate(rows):
        for index, value in enumerate(row):
            fill = MINT if row_index % 2 else "FFFFFF"
            put_cell(table.rows[row_index + 1].cells[index], value, 10, False, INK, fill, index == 0)
    document.add_paragraph()


def code_block(document: Document, title: str, source: str, explanation: str, output: str) -> None:
    heading(document, title, 2)
    body(document, explanation)
    for line in source.splitlines():
        paragraph = document.add_paragraph()
        paragraph.paragraph_format.space_before = Pt(0)
        paragraph.paragraph_format.space_after = Pt(0)
        paragraph.paragraph_format.line_spacing = 1.0
        write_run(paragraph, line if line else " ", 8, "1A1A1A", "Consolas")
        shade_paragraph(paragraph, "F4F7F5")
    body(document, output)


def shade_paragraph(paragraph, colour: str) -> None:
    props = paragraph._p.get_or_add_pPr()
    fill = OxmlElement("w:shd")
    fill.set(qn("w:fill"), colour)
    fill.set(qn("w:val"), "clear")
    props.append(fill)


def snippet_for(number: str) -> tuple[str, str]:
    relative, start, end, title = SNIPPETS[number]
    path = ROOT / relative
    lines = path.read_text(encoding="utf-8").splitlines()
    shown = "\n".join(lines[start - 1:end])
    label = f"{title}  ·  {relative}, lines {start}–{end}"
    return label, shown


def num(value, digits: int = 2) -> str:
    if value is None:
        return "not recorded"
    return f"{float(value):,.{digits}f}"


def load_projects() -> list[dict]:
    projects = []
    for folder in sorted(path for path in ROOT.iterdir() if path.is_dir() and path.name[:2].isdigit() and not path.name.startswith("99")):
        number = folder.name[:2]
        spec = json.loads((folder / "src" / "spec.json").read_text(encoding="utf-8"))
        students = []
        for raw in spec["students"]:
            name, section = [part.strip() for part in raw.split("—")]
            students.append({"name": name, "section": section})
        metrics_path = folder / "models" / "metrics.json"
        metrics = json.loads(metrics_path.read_text(encoding="utf-8")) if metrics_path.exists() else None
        sources = (folder / "data" / "data_sources.md").read_text(encoding="utf-8")
        testing = Document(folder / "documentation" / "Testing_Evidence.docx")
        testing_lines = [paragraph.text.strip() for paragraph in testing.paragraphs if paragraph.text.strip()]
        primary = folder / spec["primary_file"]
        summary = summarise(primary, spec)
        roles = {}
        matched = ASSIGNMENT[ASSIGNMENT["Project"] == spec["title"]]
        for _, row in matched.iterrows():
            roles[str(row["Student"])] = str(row["Suggested role"])
        projects.append({
            "number": number,
            "group": int(number),
            "folder": folder,
            "title": spec["title"],
            "tagline": spec.get("tagline", ""),
            "accent": spec["colors"]["accent"].replace("#", ""),
            "banner": spec.get("banner", ""),
            "quality": spec.get("quality_note", ""),
            "about": spec.get("about", []),
            "charts": [chart.get("title", "") for chart in spec.get("charts", [])],
            "students": students,
            "roles": roles,
            "metrics": metrics,
            "sources": sources,
            "testing": testing_lines,
            "summary": summary,
            "primary": spec["primary_file"],
            "pages": sorted(path.stem for path in (folder / "pages").glob("*.py")),
            "shot": folder / "outputs" / "screenshots" / "overview.png",
        })
    return projects


def summarise(path: Path, spec: dict) -> dict:
    if not path.exists():
        return {"rows": 0, "missing": True, "columns": [], "means": []}
    frame = pd.read_csv(path)
    result = {"rows": int(len(frame)), "missing": False, "columns": list(frame.columns)[:8], "means": []}
    date_col = spec.get("date_col")
    if date_col and date_col in frame.columns and len(frame):
        result["start"] = str(frame[date_col].min())
        result["end"] = str(frame[date_col].max())
    zone_col = spec.get("zone_col")
    if zone_col and zone_col in frame.columns and len(frame):
        result["zones"] = int(frame[zone_col].nunique())
    skip = {date_col, zone_col, spec.get("lat_col"), spec.get("lon_col")}
    for column in frame.columns:
        if column in skip or not pd.api.types.is_numeric_dtype(frame[column]):
            continue
        if frame[column].notna().sum() == 0:
            continue
        result["means"].append((column, float(frame[column].mean())))
        if len(result["means"]) == 4:
            break
    return result


def result_reading(project: dict) -> str:
    metrics = project["metrics"]
    if not metrics:
        rows = project["summary"]["rows"]
        return (
            f"No scored model was trained for {project['title']}. "
            f"The primary file {project['primary']} had {rows:,} rows when this package was built. "
            "A held-out accuracy is not printed because it was not calculated."
        )
    if "precision_at_5_same_first_subject" in metrics:
        return (
            f"TF-IDF cosine similarity was fit on {metrics['train_rows']} training works and scored on {metrics['queries_scored']} held-out queries. "
            f"Precision at 5, meaning the recommendation shares the query book's first Open Library subject, is {num(metrics['precision_at_5_same_first_subject'], 3)}. "
            f"{metrics['limitation']}"
        )
    selected = metrics.get("selected_model", "The saved model")
    sentence = (
        f"{selected} was selected by lowest validation MAE, with linear regression kept when it was within 2 percent of the best validation MAE. "
        f"Held-out MAE {num(metrics.get('test_mae'))}, RMSE {num(metrics.get('test_rmse'))}, R² {num(metrics.get('test_r2'), 3)}. "
        f"Historical-mean baseline MAE {num(metrics.get('baseline_test_mae'))}. "
        f"Rows: train {metrics.get('train_rows')}, validation {metrics.get('validation_rows')}, test {metrics.get('test_rows')}."
    )
    if metrics.get("test_mae") is not None and metrics.get("baseline_test_mae") is not None:
        if metrics["test_mae"] < metrics["baseline_test_mae"]:
            sentence += " On these held-out rows the selected model is closer than the historical mean."
        else:
            sentence += " On these held-out rows the historical mean is closer. The model is not a better forecast than the average."
    if metrics.get("persistence_test_mae") is not None:
        sentence += f" Yesterday's rainfall, used as persistence, has MAE {num(metrics['persistence_test_mae'])}."
    if metrics.get("interpretation"):
        sentence += " " + metrics["interpretation"]
    if metrics.get("limitation"):
        sentence += " " + metrics["limitation"]
    return sentence


def references_for(project: dict) -> list[tuple[str, str, str]]:
    number = project["number"]
    common = [
        ("Streamlit documentation", "https://docs.streamlit.io/", "Application framework used by app.py."),
        ("pandas documentation", "https://pandas.pydata.org/docs/", "Tables were read and grouped with pandas."),
    ]
    by_number = {
        "01": [
            ("Open-Meteo Air Quality API", "https://open-meteo.com/en/docs/air-quality-api", "CAMS hourly fields. Not a CPCB station feed."),
            ("Open-Meteo Historical Weather API", "https://open-meteo.com/en/docs/historical-weather-api", "Temperature, humidity, wind and precipitation joined to the air rows."),
            ("Copernicus Atmosphere Monitoring Service", "https://atmosphere.copernicus.eu/", "The atmospheric model behind the CAMS fields requested above."),
            ("Nominatim search", "https://nominatim.org/release-docs/latest/api/Search/", "Sampling-zone coordinates. Kept only inside the Haryana box used by the build."),
            ("CPCB National Air Quality Index", "https://cpcb.nic.in/national-air-quality-index/", "Category names in the application footnote. The app's indicative index is not an official bulletin."),
            ("scikit-learn", "https://scikit-learn.org/stable/", "Linear regression, random forest, gradient boosting and the metrics."),
        ],
        "02": [
            ("OpenStreetMap", "https://www.openstreetmap.org/copyright", "Road ways. Open Database Licence."),
            ("Overpass API", "https://wiki.openstreetmap.org/wiki/Overpass_API", "Download of motorway, trunk, primary, secondary and tertiary ways."),
            ("Nominatim search", "https://nominatim.org/release-docs/latest/api/Search/", "Zone coordinates used to describe the points."),
        ],
        "03": [
            ("Gurugram GTFS extract", "https://github.com/reclaimchennai/India_GTFS", "Unofficial scheduled bus feed used by the build. A licence was not stated on the downloaded file."),
            ("Nominatim search", "https://nominatim.org/release-docs/latest/api/Search/", "Sampling zones for the held-out split."),
            ("scikit-learn", "https://scikit-learn.org/stable/", "Gradient boosting compared with a historical-mean baseline."),
        ],
        "04": [
            ("OpenCV documentation", "https://docs.opencv.org/", "Laplacian variance and Canny edges. Not a trained detector."),
        ],
        "05": [
            ("Open-Meteo Historical Weather API", "https://open-meteo.com/en/docs/historical-weather-api", "Daily rainfall and weather. Not a waterlogging register."),
            ("Nominatim search", "https://nominatim.org/release-docs/latest/api/Search/", "Sampling-zone coordinates."),
            ("scikit-learn", "https://scikit-learn.org/stable/", "Random forest compared with the historical mean and with persistence."),
        ],
        "06": [
            ("CGWB groundwater levels, Haryana, 1991–2020", "https://nwdp.nwic.gov.in/dataset/956add67-cba9-41a5-9d5c-96d73db44aef/resource/1386c95c-14e4-4dae-9697-bc738d23a30e/download/gwl_manual_quarterly_cgwb_hr_1991_2020.csv", "Quarterly manual groundwater file downloaded by the build."),
            ("CGWB groundwater levels, Haryana, 2021–2025", "https://nwdp.nwic.gov.in/dataset/956add67-cba9-41a5-9d5c-96d73db44aef/resource/62fe9597-ddd1-4372-a7f5-bd62481beab3/download/gwl_manual_quarterly_cgwb_hr_2021_2025.csv", "Later quarterly file downloaded by the build."),
            ("scikit-learn", "https://scikit-learn.org/stable/", "Linear regression of groundwater level. Not a supply-hour model."),
        ],
        "07": [
            ("OpenStreetMap", "https://www.openstreetmap.org/copyright", "Waste amenities. Open Database Licence. Not collection tonnage."),
            ("Overpass API", "https://wiki.openstreetmap.org/wiki/Overpass_API", "Download of the amenity points."),
        ],
        "08": [
            ("OpenStreetMap", "https://www.openstreetmap.org/copyright", "Vegetation polygon centres. Area and NDVI were not calculated."),
            ("Overpass API", "https://wiki.openstreetmap.org/wiki/Overpass_API", "Download of the vegetation polygons."),
        ],
        "09": [
            ("UCI Appliances Energy Prediction", "https://archive.ics.uci.edu/dataset/374/appliances+energy+prediction", "One house in Stambruges, Belgium. Not DPS classrooms. Cite the UCI record if the dataset is discussed."),
            ("scikit-learn", "https://scikit-learn.org/stable/", "Linear regression of next-hour appliance energy."),
        ],
        "10": [
            ("Project collection form", "10_FoodWise/src/spec.json", "No public canteen register was used. The form is empty until the group enters its own weights."),
        ],
        "11": [
            ("Open Library Search API", "https://openlibrary.org/dev/docs/api/search", "Work metadata. Book blurbs and covers were not stored."),
            ("scikit-learn TF-IDF", "https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html", "Fit on the training works only."),
        ],
        "12": [
            ("Project collection form", "12_AquaClass/src/spec.json", "School water readings were not found online. The groundwater file was not reused as consumption."),
        ],
        "13": [
            ("OpenCV documentation", "https://docs.opencv.org/", "Photograph measurements only. No material class is predicted."),
        ],
        "14": [
            ("OpenCV documentation", "https://docs.opencv.org/", "Photograph measurements only. No plant disease is predicted."),
        ],
        "15": [
            ("OpenStreetMap", "https://www.openstreetmap.org/copyright", "Construction land-use centres. Not PM2.5 and not the AirScope table."),
            ("Overpass API", "https://wiki.openstreetmap.org/wiki/Overpass_API", "Download of those land-use points."),
        ],
        "16": [
            ("UCI Online Retail", "https://archive.ics.uci.edu/dataset/352/online+retail", "A UK online retailer, 2010–2011. Not a Gurugram shop."),
            ("scikit-learn", "https://scikit-learn.org/stable/", "Linear regression on weekly totals. The mean was closer on the test weeks."),
        ],
        "17": [
            ("OpenStreetMap", "https://www.openstreetmap.org/copyright", "Park and garden centres. No visitor counts."),
            ("Overpass API", "https://wiki.openstreetmap.org/wiki/Overpass_API", "Download of the park and garden points."),
        ],
        "18": [
            ("Keyword list in the project", "18_CivicVoice/src/extra.py", "A fixed vocabulary. Not a trained text model and not a message to MCG or GMDA."),
        ],
    }
    rows = by_number[number] + common
    rows.append(("Overview screenshot", str(project["shot"].relative_to(ROOT)), "Captured from this project's running application on 27 November 2026. It is not a third-party photograph."))
    return rows


def team_rows(project: dict) -> list[list[str]]:
    rows = []
    for index, student in enumerate(project["students"], start=1):
        rows.append([str(index), student["name"], student["section"], ""])
    return rows


def draw_cover(document: Document, project: dict, report: bool) -> None:
    section = document.sections[0]
    section.top_margin = Cm(1.3)
    section.bottom_margin = Cm(1.2)
    section.left_margin = Cm(1.6)
    section.right_margin = Cm(1.6)
    page_borders(section)
    logo = document.add_paragraph()
    logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    logo.paragraph_format.space_before = Pt(0)
    logo.paragraph_format.space_after = Pt(8)
    # Width only, so Word keeps the uploaded file's aspect ratio.
    logo.add_run().add_picture(str(LOGO), width=Cm(11.2))
    if report:
        cover_line(document, "ARTIFICIAL INTELLIGENCE", 16, DEEP, 4, 0)
        cover_line(document, "CAPSTONE PROJECT REPORT", 20, GREEN, 0, 4)
    else:
        cover_line(document, "ARTIFICIAL INTELLIGENCE", 16, DEEP, 4, 0)
        cover_line(document, "AI PROJECT LOGBOOK", 20, GREEN, 0, 4)
    cover_line(document, "Academic Session: 2026–27", 13, DEEP, 0, 6)
    bar = document.add_table(rows=1, cols=1)
    borders(bar, project["accent"], "8")
    set_width(bar, [16.5])
    put_cell(bar.cell(0, 0), project["title"], 16, True, "FFFFFF", project["accent"], True, "Georgia")
    document.add_paragraph().paragraph_format.space_after = Pt(2)
    details = [
        ["Project title", project["title"]],
        ["Project number", project["number"]],
        ["Group number", f"Group {project['group']}"],
        ["Subject", "Artificial Intelligence"],
        ["Project mentor", "Ms. Ranjana Gaur"],
    ]
    info = document.add_table(rows=len(details), cols=2)
    borders(info, GREEN)
    set_width(info, [4.6, 11.9])
    for index, (label, value) in enumerate(details):
        put_cell(info.rows[index].cells[0], label, 11, True, DEEP, MINT, False, "Georgia")
        put_cell(info.rows[index].cells[1], value, 11, False, INK, "FFFFFF")
    document.add_paragraph().paragraph_format.space_after = Pt(2)
    cover_line(document, "SUBMITTED BY", 12, "FFFFFF", 2, 2)
    # The heading above is a line; colour it by shading a one-cell table instead.
    document.paragraphs[-1].clear()
    badge = document.add_table(rows=1, cols=1)
    borders(badge, GOLD, "8")
    set_width(badge, [5.2])
    badge.alignment = WD_ALIGN_PARAGRAPH.CENTER
    put_cell(badge.cell(0, 0), "SUBMITTED BY", 12, True, "FFFFFF", GREEN, True, "Georgia")
    document.add_paragraph().paragraph_format.space_after = Pt(2)
    team = document.add_table(rows=1 + len(project["students"]), cols=4)
    borders(team, DEEP)
    set_width(team, [1.6, 6.4, 3.6, 4.9])
    for index, header in enumerate(["S. No.", "Student name", "Class and section", "CBSE roll number"]):
        put_cell(team.rows[0].cells[index], header, 10, True, "FFFFFF", DEEP, True, "Georgia")
    for index, student in enumerate(project["students"]):
        fill = MINT if index % 2 else "FFFFFF"
        put_cell(team.rows[index + 1].cells[0], str(index + 1), 11, False, INK, fill, True)
        put_cell(team.rows[index + 1].cells[1], student["name"], 11, False, INK, fill)
        put_cell(team.rows[index + 1].cells[2], student["section"], 11, False, INK, fill, True)
        put_cell(team.rows[index + 1].cells[3], "", 11, False, INK, fill)
    note = document.add_paragraph()
    note.alignment = WD_ALIGN_PARAGRAPH.CENTER
    note.paragraph_format.space_before = Pt(6)
    write_run(note, "CBSE roll numbers are left blank for each student to complete.", 9, "6F8F70", "Calibri")


def open_fields() -> list[str]:
    return [
        "CBSE roll number: each student writes their own number in the blank cell.",
        "Student signature and date: sign the declaration. Do not type a signature.",
        "Individual contribution: each student writes what they actually did. The suggested role is not that statement.",
        "Mentor signature, date and marks: left open for Ms. Ranjana Gaur.",
        "Personal reflections in the logbook: each student writes their own. They are blank here on purpose.",
    ]


def build_logbook(project: dict) -> Document:
    document = new_document()
    enable_field_update(document)
    header_footer(document, project)
    heading(document, "AI project logbook")
    body(document, f"{project['title']} is Group {project['group']} of the Class XII Artificial Intelligence capstone at Delhi Public School, Sushant Lok, Gurugram, session 2026–27. Mentor: Ms. Ranjana Gaur. This logbook follows the project cycle used in the IBM–CBSE AI project record: problem scoping, data, modelling, evaluation, the application, testing, results and reflection.")
    body(document, "Code extracts are short pieces of the program that produced this project. They are not the whole source folder. Output under each extract is the result stored in the project, or a statement that no such result exists.")
    heading(document, "1. Problem scoping")
    for block in project["about"]:
        heading(document, block["heading"], 2)
        body(document, block["body"])
    if project["banner"]:
        body(document, "Limit printed in the application: " + project["banner"])
    heading(document, "2. 4W canvas")
    body(document, "This canvas is taken from the written problem in src/spec.json. It is not an interview transcript and it does not quote a person outside the project file.")
    problem = project["about"][0]["body"] if project["about"] else project["tagline"]
    add_table(document, ["Question", "From the project brief"], [
        ["Who", "Class XII students at Delhi Public School, Sushant Lok, and the people named in the problem statement."],
        ["What", problem],
        ["Where", "Gurugram sampling or school context named in the data note. A public reference dataset is labelled as such and is not described as a Gurugram measurement."],
        ["Why", project["tagline"]],
    ], [4.0, 12.2])
    heading(document, "3. Problem statement")
    body(document, problem)
    heading(document, "4. Objectives")
    bullets(document, [
        "Keep the question narrow enough that the data in this folder can answer it.",
        "Show where each table came from, and refuse a score that was not calculated.",
        "Leave a local application that a student can run and explain.",
    ])
    body(document, "These are aims of the build. A number later in this logbook is a result only when it is tied to models/metrics.json or to the processed file.")
    heading(document, "5. Data acquisition")
    for paragraph in source_paragraphs(project):
        body(document, paragraph)
    heading(document, "6. Data exploration")
    if project["charts"]:
        body(document, "The application draws these charts from the table, not from a hand-typed summary: " + "; ".join(project["charts"]) + ".")
    write_summary(document, project)
    label, source = snippet_for(project["number"])
    code_block(
        document,
        "7. Data preparation — code. " + label,
        source,
        "The lines below are copied from the file that prepares or reads this project's data. Only this extract is printed.",
        preparation_output(project),
    )
    heading(document, "8. Modelling")
    body(document, model_paragraph(project))
    if project["metrics"] and project["metrics"].get("validation_comparison"):
        rows = []
        for item in project["metrics"]["validation_comparison"]:
            rows.append([item["model"], num(item["val_mae"]), num(item["val_rmse"]), num(item["val_r2"], 3)])
        add_table(document, ["Model", "Validation MAE", "Validation RMSE", "Validation R²"], rows, [5.5, 3.6, 3.6, 3.5])
    heading(document, "9. Evaluation")
    body(document, result_reading(project))
    if project["metrics"] and project["metrics"].get("split"):
        body(document, "Split: " + project["metrics"]["split"])
    heading(document, "10. Application implementation")
    body(document, "The running application is Streamlit. Pages in this folder: " + ", ".join(page.replace("_", " ") for page in project["pages"]) + ".")
    body(document, "Shared screen code for this project is in src/kit.py. Project-specific behaviour is in src/spec.json and, where present, src/extra.py.")
    heading(document, "11. Testing")
    for line in project["testing"]:
        body(document, line)
    body(document, "The automated check is not a user test. No student observation from a classroom trial is printed here, because none was stored as a test record.")
    heading(document, "12. Results")
    body(document, result_reading(project))
    if project["shot"].exists():
        add_picture(document, project)
    document.add_page_break()
    heading(document, "13. Reflections")
    body(document, "Each student writes a short reflection after the work: what they can explain, what the project must not claim, and what they would collect next. The lines below are blank on purpose. Do not copy one paragraph for the whole group.")
    for student in project["students"]:
        heading(document, student["name"] + ", " + student["section"], 2)
        body(document, "Student writes this reflection. It is not filled in by the template.")
        body(document, "")
    heading(document, "Fields still open")
    bullets(document, open_fields())
    return document


def source_paragraphs(project: dict) -> list[str]:
    lines = []
    for raw in project["sources"].splitlines():
        text = raw.strip()
        if not text or text.startswith("#") or text.startswith("Primary file") or text.startswith("Rows when") or text.startswith("Date range") or text.startswith("data_origin") or text.startswith("Raw downloads") or text.startswith("The collection") or text.startswith("Transformations") or text.startswith("If a download"):
            continue
        lines.append(text)
    summary = project["summary"]
    lines.append(f"Primary file: {project['primary']}. Rows in the file when this package was built: {summary['rows']:,}.")
    if summary.get("start"):
        lines.append(f"Date range in that file: {summary['start']} to {summary['end']}.")
    return lines


def preparation_output(project: dict) -> str:
    summary = project["summary"]
    if summary.get("missing"):
        return "The primary file was not in the folder when this package was built, so there is no prepared-table output to show."
    if summary["rows"] == 0:
        return "The observations file exists and has 0 data rows. No guessed rows were added."
    means = ", ".join(f"mean {name} = {num(value)}" for name, value in summary["means"]) or "no numeric mean was required"
    return f"The prepared file has {summary['rows']:,} rows. {means}. These figures were calculated from the file. They are not a model score."


def model_paragraph(project: dict) -> str:
    metrics = project["metrics"]
    if not metrics:
        if project["number"] in {"04", "13", "14"}:
            return "The photograph page measures sharpness, edge share and colour. It does not train a classifier and it does not name a class unless a student types a label."
        if project["number"] == "18":
            return "The checker counts words from a fixed list. It is a rule. It was not trained, and it has no accuracy because the sentences were not a labelled test set."
        if project["number"] in {"10", "12"}:
            return "No model was trained. The collection file had no rows, and a score will not be invented from an empty table."
        return "No predictor was trained. The page describes the downloaded locations. It does not report accuracy."
    if "algorithm" in metrics:
        return f"Algorithm recorded in metrics.json: {metrics['algorithm']}. {metrics.get('split', '')}"
    features = ", ".join(metrics.get("features", []))
    return f"Task: {metrics.get('task', 'regression')}. Features: {features}. Target: {metrics.get('target', '')}. Seed {metrics.get('seed', 42)}. Training date recorded in the file: {metrics.get('training_date', '')}."


def write_summary(document: Document, project: dict) -> None:
    summary = project["summary"]
    if summary.get("missing") or summary["rows"] == 0:
        body(document, "There is no populated table to explore yet. Charts stay empty rather than being drawn from invented rows.")
        return
    rows = [["Rows", f"{summary['rows']:,}"]]
    if summary.get("zones"):
        rows.append(["Sampling zones in the file", str(summary["zones"])])
    if summary.get("start"):
        rows.append(["First date in the file", summary["start"]])
        rows.append(["Last date in the file", summary["end"]])
    for name, value in summary["means"]:
        rows.append([f"Mean of {name}", num(value)])
    add_table(document, ["Item calculated from the file", "Value"], rows, [8.0, 8.2])
    if summary["columns"]:
        body(document, "Columns at the start of the file: " + ", ".join(summary["columns"]) + ".")


def add_picture(document: Document, project: dict) -> None:
    image = Image.open(project["shot"])
    width_px, height_px = image.size
    width_cm = 15.2
    height_cm = width_cm * height_px / width_px
    if height_cm > 16.0:
        height_cm = 16.0
        width_cm = height_cm * width_px / height_px
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    run.add_picture(str(project["shot"]), width=Cm(width_cm))
    caption = document.add_paragraph()
    caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
    write_run(caption, f"Figure 1. {project['title']} overview, captured on {TODAY}. The capture includes the Streamlit navigation from that session. Inner pages were not captured, so they are not shown as further figures.", 10, GREEN, "Calibri")


def build_report(project: dict) -> Document:
    document = new_document()
    enable_field_update(document)
    header_footer(document, project)
    heading(document, "Contents")
    paragraph = document.add_paragraph()
    add_toc(paragraph)
    document.add_page_break()
    sections = report_sections(project)
    for index, (title, paragraphs, points) in enumerate(sections, start=1):
        heading(document, f"{index}. {title}")
        for text in paragraphs:
            body(document, text)
        if points:
            bullets(document, points)
        if title == "Dataset details":
            write_summary(document, project)
        if title == "Algorithms used":
            label, source = snippet_for(project["number"])
            code_block(
                document,
                "Code used for this stage. " + label,
                source,
                "This extract is the part of the implementation that does the step named above. The rest of the source stays in the project folder and is not pasted here.",
                preparation_output(project),
            )
        if title == "Model evaluation" and project["metrics"] and project["metrics"].get("validation_comparison"):
            rows = [[item["model"], num(item["val_mae"]), num(item.get("val_r2"), 3)] for item in project["metrics"]["validation_comparison"]]
            add_table(document, ["Model compared", "Validation MAE", "Validation R²"], rows, [6.5, 4.8, 4.9])
        if title == "Application screenshots":
            if project["shot"].exists():
                add_picture(document, project)
            else:
                body(document, "The overview screenshot file was not in outputs/screenshots when this package was built, so no image is inserted.")
    heading(document, "Fields still open")
    bullets(document, open_fields())
    return document


def report_sections(project: dict) -> list[tuple[str, list[str], list[str]]]:
    problem = project["about"][0]["body"] if project["about"] else project["tagline"]
    about_text = [block["body"] for block in project["about"]]
    reading = result_reading(project)
    refs = references_for(project)
    return [
        ("Introduction", [
            f"This report is the Class XII Artificial Intelligence capstone for {project['title']}, Group {project['group']}, at Delhi Public School, Sushant Lok, Gurugram, academic session 2026–27. The mentor is Ms. Ranjana Gaur.",
            problem,
            project["tagline"],
        ], []),
        ("Abstract", [reading, project["banner"]], []),
        ("Problem statement", [problem, project["quality"]], []),
        ("Objectives", ["The build aims to do only what the files in this folder support."], [
            "State the question in the words already used by the application.",
            "Use the downloaded or collected table, and label a reference dataset when it is not a Gurugram measurement.",
            "Report a model number only when models/metrics.json contains it.",
            "Keep the disclaimer that is already on the application screen.",
        ]),
        ("Scope", [
            "In scope: the table, screens and tests present in this project folder.",
            "Out of scope: any official warning, municipal filing, medical or food-safety certificate, or count that the source file does not contain.",
            project["banner"] or project["quality"],
        ], []),
        ("Background research", source_paragraphs(project), []),
        ("Existing solutions", [
            "A separate literature matrix was not filed for this project. The sources that were actually called or cited are listed in the bibliography.",
            "Public websites and official systems already answer a wider question than this capstone. This application does not replace them. It shows the narrower table the group can explain.",
        ], []),
        ("Proposed solution", about_text, []),
        ("AI project cycle", [
            "Problem scoping uses the written brief in src/spec.json.",
            "Data acquisition uses the sources in data/data_sources.md. Empty collection files were left empty.",
            "Exploration is the chart list in the application and the summary calculated from the primary file.",
            "Modelling is the saved metrics file where one exists, and an explicit statement where it does not.",
            "Deployment is the local Streamlit application. It does not send a record to an outside office.",
        ], []),
        ("Data acquisition", source_paragraphs(project), []),
        ("Dataset details", [f"Primary file recorded in the specification: {project['primary']}."], []),
        ("Data preprocessing", [project["quality"], project["metrics"].get("split", "No train-test split was saved, because no scored model was fit.") if project["metrics"] else "No preprocessing for a scored model was run. Rows were not invented to fill the table."], []),
        ("Exploratory data analysis", ["Chart titles coded in this project: " + ("; ".join(project["charts"]) if project["charts"] else "this project does not code a chart until a table exists.")], []),
        ("Algorithms used", [model_paragraph(project)], []),
        ("Model training", [model_paragraph(project), "Training date in the metrics file: " + project["metrics"].get("training_date", "no metrics file") if project["metrics"] else "Training was not run. See the modelling paragraph for the reason."], []),
        ("Model evaluation", [reading], []),
        ("System architecture", [
            "app.py starts the Streamlit application. src/spec.json holds the project text, colours and column names. src/kit.py draws the shared screens. models/metrics.json is present only when a model was evaluated. data/ holds the table or the empty collection file.",
            "Pages: " + ", ".join(project["pages"]) + ".",
        ], []),
        ("Application design", [
            project["tagline"],
            "The first screen shows the project name, the data warning, and either the table summary or an empty state. Filters do not create rows that were not in the file.",
        ], []),
        ("Application screenshots", [
            f"One overview image was captured on {TODAY} and is printed below. Map, predict and model pages were not captured separately, so this report does not include them as figures.",
        ], []),
        ("Testing", project["testing"] + ["These checks do not replace a student signing the declaration, and they are not a field trial."], []),
        ("Results and analysis", [reading], []),
        ("Limitations", [project["metrics"].get("limitation", project["banner"] or project["quality"]) if project["metrics"] else (project["banner"] or project["quality"])], []),
        ("Ethical considerations", ethics(project), []),
        ("Future scope", future(project), []),
        ("Conclusion", [reading, "The group can submit this report with the logbook. Roll numbers, reflections, contribution statements and the mentor's signature are still to be written by the people named on the cover."], []),
        ("References", ["The same working links are printed in 08_References_and_Bibliography.docx."], [f"{label}: {url}" for label, url, _note in refs]),
    ]


def ethics(project: dict) -> list[str]:
    notes = [
        "Do not present a classroom prototype as an official Gurugram notice.",
        "Do not add names, phone numbers or photographs of residents to a stored table.",
    ]
    extra = {
        "01": "The indicative AQI uses daily CAMS means. It is not a health warning and not a CPCB bulletin.",
        "04": "A sharpness number is not a road-safety instruction.",
        "05": "A rainfall figure is not a waterlogging alert and not an instruction to use a road.",
        "06": "A groundwater level is not a statement of how many hours water will come to a house.",
        "10": "Do not type guessed leftovers, and do not store student names in the canteen table.",
        "14": "A colour measurement is not a plant diagnosis and not a pesticide instruction.",
        "16": "The UK reference forecast must not be used to order stock for a local shop.",
        "18": "Saving a sentence in the school log does not file it with MCG or GMDA.",
    }
    if project["number"] in extra:
        notes.append(extra[project["number"]])
    return notes


def future(project: dict) -> list[str]:
    pending = {
        "01": "A later comparison could use a CPCB station file if the group obtains it lawfully. The CAMS result should stay labelled as CAMS.",
        "02": "Counted vehicles, with the interval and the place, can be added by the group. Map roads must not be renamed as those counts.",
        "03": "Passenger counts would be a different target. The current target remains scheduled trips.",
        "04": "Labelled photographs can support a detector later. No accuracy should be written until a held-out confusion matrix exists.",
        "05": "Dated waterlogging observations would be a new table. The rainfall model should stay labelled as rainfall.",
        "06": "Supply duration would be a separate log. It should not be copied into the groundwater column.",
        "07": "Waste photographs and weights can be collected. The  amenity points are not a city waste census.",
        "08": "Do not add an NDVI percentage unless a licensed scene is actually processed.",
        "09": "Classroom meter readings would be a new file. The Belgian house result must keep its label.",
        "10": "The group still needs preparation, served quantity and leftovers. No model exists until that file has enough rows.",
        "11": "A school catalogue import would change the recommendations. Open Library availability is not the school shelf.",
        "12": "Block-wise water readings are still to be entered. The groundwater file is not a substitute.",
        "13": "Labelled photographs of materials can be collected later. The current page does not predict a class.",
        "14": "Labelled leaf photographs can be collected later. The current page does not name a disease.",
        "15": "Road-dust observations can be added. Construction points stay as map context, not as PM2.5.",
        "16": "A local shop's own sales file would be a new model. This UK series must not set an order quantity.",
        "17": "Visitor and facility notes can be collected. Park centres are not visitor counts.",
        "18": "A text model can wait until the group has labelled its own sentences. Keyword matches stay a rule until then.",
    }
    return [pending[project["number"]], "That collection has not been added in this print copy."]


def build_contribution(project: dict) -> Document:
    document = new_document()
    header_footer(document, project)
    heading(document, "Team contribution and declaration")
    body(document, f"Project: {project['title']}. Project number: {project['number']}. Group {project['group']}. Subject: Artificial Intelligence. Session: 2026–27. Mentor: Ms. Ranjana Gaur. School: Delhi Public School, Sushant Lok, Gurugram.")
    body(document, "The suggested role comes from the portfolio assignment. It is not a statement that the student has finished that work. The confirmation, evidence, signature and date columns are blank so each student can complete them.")
    rows = []
    for student in project["students"]:
        role = project["roles"].get(student["name"], "Not listed against this name in the assignment file")
        rows.append([student["name"], student["section"], role + " (suggested, not confirmed)", "", "", "", ""])
    add_table(
        document,
        ["Student", "Class and section", "Suggested role", "Work the student confirms", "Evidence the student can show", "Signature", "Date"],
        rows,
        [2.6, 1.8, 3.2, 2.6, 2.4, 2.0, 1.6],
    )
    heading(document, "Declaration")
    body(document, "We are the students named above. Each person who signs confirms that their contribution statement is their own and that this capstone was prepared for Delhi Public School, Sushant Lok, Gurugram, in session 2026–27. A signature is not printed in advance. Roll numbers are written by hand on the cover.")
    sign = document.add_table(rows=1 + len(project["students"]), cols=4)
    borders(sign, GREEN)
    set_width(sign, [5.0, 3.4, 4.0, 3.8])
    for index, header in enumerate(["Student", "Class and section", "Signature", "Date"]):
        put_cell(sign.rows[0].cells[index], header, 10, True, "FFFFFF", DEEP, True)
    for index, student in enumerate(project["students"]):
        put_cell(sign.rows[index + 1].cells[0], student["name"], 11, False, INK, "FFFFFF")
        put_cell(sign.rows[index + 1].cells[1], student["section"], 11, False, INK, "FFFFFF", True)
        put_cell(sign.rows[index + 1].cells[2], "", 11)
        put_cell(sign.rows[index + 1].cells[3], "", 11)
    document.add_paragraph()
    heading(document, "Mentor verification")
    body(document, "Left open for Ms. Ranjana Gaur. No mark is entered in this file.")
    add_table(document, ["Field", "Entry"], [
        ["Mentor name", "Ms. Ranjana Gaur"],
        ["Comment", ""],
        ["Signature", ""],
        ["Date", ""],
        ["Official marks", ""],
    ], [5.0, 11.2])
    return document


def build_references(project: dict) -> Document:
    document = new_document()
    header_footer(document, project)
    heading(document, "References and bibliography")
    body(document, f"Sources actually used for {project['title']}, Group {project['group']}. Access date recorded by the data build: 27 November 2026. A link is included only where the build or the application used that source. Unused catalogues are not listed as if they had been downloaded.")
    rows = [[label, url, note] for label, url, note in references_for(project)]
    add_table(document, ["Source", "Where to open it", "What was used"], rows, [4.2, 6.4, 5.6])
    heading(document, "Licence and attribution")
    bullets(document, [
        "OpenStreetMap data, where this project uses it, is under the Open Database Licence. The project does not claim ownership of the map.",
        "UCI datasets stay attributed to the UCI Machine Learning Repository and the original donors named on the dataset page.",
        "Open-Meteo and CAMS fields are model output. They are not relabelled as CPCB monitors.",
        "The Gurugram GTFS file did not state a licence in the download used here. It is described as an unofficial schedule.",
        "Screenshots are captures of this project's own application.",
        "Python libraries are used under their own licences. Versions requested by this project are in requirements.txt: Streamlit, pandas, NumPy, scikit-learn, Plotly, Matplotlib, OpenCV, Folium, python-docx, openpyxl, joblib, requests and Pillow.",
    ])
    if project["number"] not in {"02", "07", "08", "15", "17"}:
        body(document, "This project does not include an OpenStreetMap extract in its primary table. The OpenStreetMap sentence above applies only if a later edit adds one.")
    if project["number"] not in {"09", "16"}:
        body(document, "This project does not train on a UCI table. The UCI sentence above is general attribution guidance and is not a claim that this project downloaded a UCI file.")
    return document


def build_guidelines(project: dict) -> str:
    names = "; ".join(f"{student['name']} ({student['section']})" for student in project["students"])
    lines = [
        f"PRINTING GUIDELINES — {project['title']} — Group {project['group']}",
        "Delhi Public School, Sushant Lok, Gurugram",
        "Artificial Intelligence, session 2026–27",
        "Mentor: Ms. Ranjana Gaur",
        "",
        f"Students: {names}",
        "",
        "Print these files, in this order, for the physical submission.",
        "Do not print the application source, the dataset folder, or the development documents outside this folder.",
        "",
        "Logbook set",
        "1. 01_Logbook_Cover_Page.docx",
        "2. 02_Project_Logbook.docx",
        "Or print 05_Logbook_Print_Ready.pdf, which is those two Word files exported in that order.",
        "",
        "Report set",
        "3. 03_Project_Report_Cover_Page.docx",
        "4. 04_Detailed_Project_Report.docx",
        "Or print 06_Project_Report_Print_Ready.pdf, which is those two Word files exported in that order.",
        "",
        "Also print",
        "7. 07_Team_Contribution_and_Declaration.docx",
        "8. 08_References_and_Bibliography.docx",
        "",
        "Printer settings",
        "- Paper: A4.",
        "- Orientation: portrait.",
        "- Colour if available. The text remains readable in black and white; green and gold print as dark and mid grey.",
        "- Scale: Actual size, or Fit to page only if the printer adds a hard margin. Do not print two pages on one sheet.",
        "- Margins are already set for binding. Do not choose narrow margins that clip the border.",
        "- Print on one side unless the teacher asks for both sides. If both sides are used, turn on the long edge.",
        "- The cover is page 1 of each PDF. Body page numbers then follow the Word file.",
        "",
        "Write these by hand before the file is submitted",
    ]
    lines.extend(f"- {item}" for item in open_fields())
    lines.extend([
        "",
        "What this package already contains",
        f"- Project title: {project['title']}.",
        f"- Group {project['group']}, project number {project['number']}.",
        "- The result paragraph is taken from this project's metrics file or from the statement that no model was scored.",
        "- The official school logo is already on both cover pages. Do not redraw it or add a separate school-name heading.",
        "- The overview figure is the screenshot stored in this project.",
        "",
        "Result to keep in view while speaking",
        result_reading(project),
        "",
    ])
    return "\n".join(lines) + "\n"


def save_all(project: dict) -> Path:
    destination = project["folder"] / "PRINT_READY_SUBMISSION"
    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir()
    cover = new_document(False)
    draw_cover(cover, project, False)
    cover.save(destination / "01_Logbook_Cover_Page.docx")
    build_logbook(project).save(destination / "02_Project_Logbook.docx")
    report_cover = new_document(False)
    draw_cover(report_cover, project, True)
    report_cover.save(destination / "03_Project_Report_Cover_Page.docx")
    build_report(project).save(destination / "04_Detailed_Project_Report.docx")
    build_contribution(project).save(destination / "07_Team_Contribution_and_Declaration.docx")
    build_references(project).save(destination / "08_References_and_Bibliography.docx")
    (destination / "PRINTING_GUIDELINES.txt").write_text(build_guidelines(project), encoding="utf-8")
    return destination


def main() -> None:
    projects = load_projects()
    if len(projects) != 18:
        raise SystemExit(f"Expected 18 projects, found {len(projects)}")
    for project in projects:
        print(save_all(project))


if __name__ == "__main__":
    main()
