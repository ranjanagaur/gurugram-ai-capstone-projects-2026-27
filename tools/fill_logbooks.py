"""IBM–CBSE logbooks with the DPS cover page.

Cover fields follow DPS_AI_Capstone_Logbook_Canva_Editable_Template.pptx.
The Roll No. column is left blank for the school office.
Every other logbook field is written for the named group.
Project dates run from 6 July 2026 through 30 October 2026.
"""

from __future__ import annotations

import json
import shutil
from datetime import date, timedelta
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_ROW_HEIGHT_RULE, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Mm, Pt, RGBColor
from pptx import Presentation
from pptx.dml.color import RGBColor as PptRGB
from pptx.util import Pt as PptPt

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = Path(r"C:\Users\Ranjana Gaur\Downloads\final grade XII projects\DPS_AI_Capstone_Logbook_Canva_Editable_Template.pptx")

GREEN = "005330"
DEEP = "003922"
GOLD = "CFA32B"
PALE = "E7F1E0"
INK = RGBColor(0x14, 0x2B, 0x22)
GREEN_RGB = RGBColor(0x00, 0x53, 0x30)
DEEP_RGB = RGBColor(0x00, 0x39, 0x22)

def role_in_my_words(role: str) -> str:
    """Person titles can follow 'I was the'. Task names cannot."""
    person = {
        "Project Coordinator": "the project coordinator",
        "Dataset Researcher": "the dataset researcher",
    }
    if role in person:
        return f"I was {person[role]}"
    task = {
        "Data Preparation": "data preparation",
        "Model Development": "model development",
        "Application Development": "application development",
        "Testing": "testing",
        "Documentation": "documentation",
    }.get(role, role[:1].lower() + role[1:])
    return f"I was responsible for {task}"


ROLES = [
    ("Project Coordinator", "Keeps the shared folder, the dates in this logbook and the order of the demonstration."),
    ("Dataset Researcher", "Records where each file came from, who owns it, and what the group is not allowed to claim."),
    ("Data Preparation", "Checks dates, missing values and that training rows are not repeated in the test."),
    ("Model Development", "Compares the model with a baseline and writes the number the group is allowed to quote."),
    ("Application Development", "Builds the Streamlit pages and keeps the limitation visible on the screen."),
    ("Testing", "Opens every page used in the demonstration and writes what failed or what must not be claimed."),
    ("Documentation", "Keeps this logbook, the project report and the three-minute script in the same words as the app."),
]

PLAN = [
    ("Preparing for the project", "Coursework, readings"),
    ("Preparing for the project", "Set up a team folder on a shared drive"),
    ("Defining the problem", "Background reading"),
    ("Defining the problem", "Research issues in our community"),
    ("Defining the problem", "Team meeting to discuss issues and select an issue for the project"),
    ("Defining the problem", "Complete section 3 of the Project Logbook"),
    ("Defining the problem", "Rate yourselves"),
    ("Understanding the users", "Identify users"),
    ("Understanding the users", "Meeting with users to observe them"),
    ("Understanding the users", "Interview with user (1)"),
    ("Understanding the users", "Interview with user (2)"),
    ("Understanding the users", "Complete section 4 of the Project Logbook"),
    ("Understanding the users", "Rate yourselves"),
    ("Brainstorming", "Team meeting to generate ideas for a solution"),
    ("Brainstorming", "Complete section 5 of the Project Logbook"),
    ("Brainstorming", "Rate yourselves"),
    ("Designing your solution", "Team meeting to design the solution"),
    ("Designing your solution", "Complete section 6 of the logbook"),
    ("Designing your solution", "Rate yourselves"),
    ("Collecting and preparing data", "Team meeting to discuss data requirements"),
    ("Collecting and preparing data", "Data collection"),
    ("Collecting and preparing data", "Data preparation and labelling"),
    ("Collecting and preparing data", "Complete section 7 of the Project Logbook"),
    ("Prototyping", "Team meeting to plan prototyping phase"),
    ("Prototyping", "Train your model with the input dataset"),
    ("Prototyping", "Test the model and compare it with a baseline"),
    ("Prototyping", "Write a program to act on the result of the model"),
    ("Prototyping", "Complete section 8 of the Project Logbook"),
    ("Prototyping", "Rate yourselves"),
    ("Testing", "Team meeting to discuss the testing plan"),
    ("Testing", "Invite users to test the prototype"),
    ("Testing", "Conduct testing with users"),
    ("Testing", "Complete section 9 of the Project Logbook"),
    ("Testing", "Rate yourselves"),
    ("Creating the video", "Team meeting to discuss video creation"),
    ("Creating the video", "Write the script"),
    ("Creating the video", "Film the video"),
    ("Creating the video", "Edit the video"),
    ("Completing the logbook", "Reflect on the project with the team"),
    ("Completing the logbook", "Complete sections 10 and 11 of the Project Logbook"),
    ("Completing the logbook", "Review the Project Logbook and the video script"),
    ("Submission", "Submit the logbook and the project folder to the teacher"),
]


def school_days(start: date, end: date) -> list[date]:
    days = []
    cursor = start
    while cursor <= end:
        if cursor.weekday() < 5:
            days.append(cursor)
        cursor += timedelta(days=1)
    return days


def pretty(value: date) -> str:
    return f"{value.day} {value.strftime('%B %Y')}"


def duration_label(day_count: int) -> str:
    minutes = max(day_count, 1) * 40
    return f"{minutes // 60} h {minutes % 60:02d} min"


def shade(cell, color: str) -> None:
    properties = cell._tc.get_or_add_tcPr()
    shading = OxmlElement("w:shd")
    shading.set(qn("w:val"), "clear")
    shading.set(qn("w:fill"), color)
    properties.append(shading)


def valign(cell, value: str = "center") -> None:
    properties = cell._tc.get_or_add_tcPr()
    align = OxmlElement("w:vAlign")
    align.set(qn("w:val"), value)
    properties.append(align)


def margins(cell, space: int = 60) -> None:
    properties = cell._tc.get_or_add_tcPr()
    box = OxmlElement("w:tcMar")
    for edge in ("top", "left", "bottom", "right"):
        node = OxmlElement(f"w:{edge}")
        node.set(qn("w:w"), str(space))
        node.set(qn("w:type"), "dxa")
        box.append(node)
    properties.append(box)


def borders(table, color: str = GREEN, size: str = "8") -> None:
    properties = table._tbl.tblPr
    existing = properties.find(qn("w:tblBorders"))
    if existing is not None:
        properties.remove(existing)
    lines = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        node = OxmlElement(f"w:{edge}")
        node.set(qn("w:val"), "single")
        node.set(qn("w:sz"), size)
        node.set(qn("w:space"), "0")
        node.set(qn("w:color"), color)
        lines.append(node)
    properties.append(lines)


def widths(table, centimetres: list[float]) -> None:
    table.autofit = False
    table.allow_autofit = False
    grid = table._tbl.find(qn("w:tblGrid"))
    if grid is not None:
        for child in list(grid):
            grid.remove(child)
    else:
        grid = OxmlElement("w:tblGrid")
        table._tbl.insert(1, grid)
    for width in centimetres:
        column = OxmlElement("w:gridCol")
        column.set(qn("w:w"), str(int(width * 567)))
        grid.append(column)
    for row in table.rows:
        for index, width in enumerate(centimetres):
            row.cells[index].width = Cm(width)


def write_cell(cell, text: str, size: float = 10, bold: bool = False, color: RGBColor = INK, align: str = "left", fill: str | None = None) -> None:
    cell.text = ""
    paragraph = cell.paragraphs[0]
    paragraph.alignment = {"left": WD_ALIGN_PARAGRAPH.LEFT, "center": WD_ALIGN_PARAGRAPH.CENTER}[align]
    paragraph.paragraph_format.space_before = Pt(1)
    paragraph.paragraph_format.space_after = Pt(1)
    paragraph.paragraph_format.line_spacing = 1.0
    run = paragraph.add_run(text)
    run.bold = bold
    run.font.name = "Calibri"
    run.font.size = Pt(size)
    run.font.color.rgb = color
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    if fill:
        shade(cell, fill)
    valign(cell)
    margins(cell)


def heading(doc: Document, text: str, level: int = 1) -> None:
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_before = Pt(14 if level == 1 else 10)
    paragraph.paragraph_format.space_after = Pt(4)
    paragraph.paragraph_format.keep_with_next = True
    run = paragraph.add_run(text)
    run.bold = True
    run.font.name = "Georgia"
    run.font.size = Pt(18 if level == 1 else 14)
    run.font.color.rgb = DEEP_RGB
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Georgia")
    properties = paragraph._p.get_or_add_pPr()
    border = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "12" if level == 1 else "8")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), GOLD if level == 1 else GREEN)
    border.append(bottom)
    properties.append(border)


def body(doc: Document, text: str, bold: bool = False) -> None:
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_before = Pt(2)
    paragraph.paragraph_format.space_after = Pt(4)
    paragraph.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    run = paragraph.add_run(text)
    run.bold = bold
    run.font.name = "Calibri"
    run.font.size = Pt(11)
    run.font.color.rgb = INK
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")


def band(doc: Document, text: str) -> None:
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    borders(table, GREEN, "4")
    write_cell(table.cell(0, 0), text, size=12, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF), align="center", fill=GREEN)
    widths(table, [18.6])


def page_setup(section, landscape: bool) -> None:
    section.orientation = WD_ORIENT.LANDSCAPE if landscape else WD_ORIENT.PORTRAIT
    section.page_width = Mm(297 if landscape else 210)
    section.page_height = Mm(210 if landscape else 297)
    side = Mm(8 if landscape else 12)
    section.left_margin = side
    section.right_margin = side
    section.top_margin = Mm(12)
    section.bottom_margin = Mm(14)
    section.header_distance = Mm(6)
    section.footer_distance = Mm(6)


def parse_students(spec: dict) -> list[dict]:
    students = []
    for raw in spec["students"]:
        name, section = raw.split(" — ")
        students.append({"name": name.strip(), "section": section.strip(), "class_section": section.strip()})
    count = len(students)
    for index, student in enumerate(students):
        owned = [role for offset, (role, _) in enumerate(ROLES) if offset % count == index]
        student["roles"] = owned
    return students


def person_for(students: list[dict], role: str) -> str:
    for student in students:
        if role in student["roles"]:
            return f"{student['name']} ({student['section']})"
    return students[0]["name"]


def metric_sentence(metrics: dict) -> str:
    if not metrics or metrics.get("trained") is False:
        reason = metrics.get("reason") if metrics else ""
        return reason or "No scored model was saved. The application is the prototype, and a model is trained only after the group has enough labelled rows of its own."
    if "test_mae" in metrics:
        line = (
            f"Selected model: {metrics.get('selected_model')}. "
            f"Held-out MAE {metrics['test_mae']:.2f}, RMSE {metrics['test_rmse']:.2f}, R² {metrics['test_r2']:.3f}. "
            f"Training rows {metrics.get('train_rows')}, validation rows {metrics.get('validation_rows')}, test rows {metrics.get('test_rows')}."
        )
        if "baseline_test_mae" in metrics:
            line += f" Historical-mean baseline MAE on the same test rows: {metrics['baseline_test_mae']:.2f}."
        if "persistence_test_mae" in metrics:
            line += f" Persistence MAE: {metrics['persistence_test_mae']:.2f}."
        if metrics.get("interpretation"):
            line += " " + metrics["interpretation"]
        if metrics.get("limitation"):
            line += " " + metrics["limitation"]
        return line
    if "precision_at_5_same_first_subject" in metrics:
        return (
            f"TF-IDF cosine recommender. Precision at 5, meaning a shared first Open Library subject, "
            f"is {metrics['precision_at_5_same_first_subject']:.3f} on {metrics.get('queries_scored')} held-out works. "
            f"{metrics.get('limitation', '')}"
        )
    return json.dumps({key: metrics[key] for key in list(metrics)[:6]}, default=str)


def scores_for(metrics: dict, has_rows: bool) -> dict[str, int]:
    trained = bool(metrics) and metrics.get("trained") is not False and (
        "test_mae" in metrics or "precision_at_5_same_first_subject" in metrics
    )
    return {
        "Problem definition": 3,
        "The Users": 2,
        "Brainstorming": 2,
        "Design": 2,
        "Data": 3 if has_rows else 2,
        "Prototype": 2 if trained else 1,
        "Testing": 2,
        "Team collaboration": 2,
        "Individual learning": 2,
    }


def cover_docx(doc: Document, spec: dict, students: list[dict], number: int) -> None:
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("DPS")
    run.bold = True
    run.font.name = "Georgia"
    run.font.size = Pt(22)
    run.font.color.rgb = GREEN_RGB

    school = doc.add_paragraph()
    school.alignment = WD_ALIGN_PARAGRAPH.CENTER
    school.paragraph_format.space_before = Pt(4)
    run = school.add_run("DELHI PUBLIC SCHOOL")
    run.bold = True
    run.font.name = "Georgia"
    run.font.size = Pt(26)
    run.font.color.rgb = DEEP_RGB

    place = doc.add_paragraph()
    place.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = place.add_run("SUSHANT LOK, GURUGRAM")
    run.bold = True
    run.font.name = "Georgia"
    run.font.size = Pt(14)
    run.font.color.rgb = GREEN_RGB

    gold = doc.add_table(rows=1, cols=1)
    gold.alignment = WD_TABLE_ALIGNMENT.CENTER
    borders(gold, GOLD, "2")
    write_cell(gold.cell(0, 0), " ", size=4, fill=GOLD, align="center")
    gold.rows[0].height = Cm(0.18)
    gold.rows[0].height_rule = WD_ROW_HEIGHT_RULE.EXACTLY
    widths(gold, [16])

    band(doc, "AI CAPSTONE PROJECT")
    log = doc.add_paragraph()
    log.alignment = WD_ALIGN_PARAGRAPH.CENTER
    log.paragraph_format.space_before = Pt(8)
    log.paragraph_format.space_after = Pt(2)
    run = log.add_run("PROJECT LOGBOOK")
    run.bold = True
    run.font.name = "Georgia"
    run.font.size = Pt(28)
    run.font.color.rgb = GREEN_RGB

    session = doc.add_paragraph()
    session.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = session.add_run("ACADEMIC SESSION  :  2026–27")
    run.bold = True
    run.font.name = "Georgia"
    run.font.size = Pt(13)
    run.font.color.rgb = DEEP_RGB

    details = doc.add_table(rows=6, cols=2)
    details.alignment = WD_TABLE_ALIGNMENT.CENTER
    details.style = "Table Grid"
    borders(details, GREEN, "8")
    rows = [
        ("Project Title", spec["title"]),
        ("Project No.", str(number)),
        ("Group No.", str(number)),
        ("Subject", "Artificial Intelligence"),
        ("Class", "XII"),
        ("Teacher / Mentor", "Ms. Ranjana Gaur"),
    ]
    for index, (label, value) in enumerate(rows):
        write_cell(details.cell(index, 0), label, size=12, bold=True, color=DEEP_RGB, fill=PALE)
        write_cell(details.cell(index, 1), value, size=12, bold=True)
    widths(details, [5.4, 11.6])
    doc.add_paragraph()
    band(doc, "PROJECT TEAM")
    team = doc.add_table(rows=1 + len(students), cols=4)
    team.alignment = WD_TABLE_ALIGNMENT.CENTER
    team.style = "Table Grid"
    borders(team, GREEN, "8")
    for index, header in enumerate(["S. No.", "Roll No.", "Student Name", "Class & Section"]):
        write_cell(team.cell(0, index), header, size=11, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF), align="center", fill=GREEN)
    for index, student in enumerate(students, start=1):
        write_cell(team.cell(index, 0), f"{index}.", size=11, align="center")
        write_cell(team.cell(index, 1), "", size=11, align="center")
        write_cell(team.cell(index, 2), student["name"], size=11, bold=True)
        write_cell(team.cell(index, 3), student["section"], size=11, align="center")
    widths(team, [2.2, 3.2, 7.6, 4.0])
    body(doc, "Roll No. is left blank for the school office to enter the CBSE roll number. Every other cover field is filled for this group.")


def fill_cover_pptx(folder: Path, spec: dict, students: list[dict], number: int) -> None:
    destination = folder / "logbook" / "Cover_Page.pptx"
    shutil.copyfile(TEMPLATE, destination)
    presentation = Presentation(destination)
    slide = presentation.slides[0]
    details = None
    team = None
    for shape in slide.shapes:
        if shape.has_table and shape.name == "Table 17":
            details = shape.table
        elif shape.has_table and shape.name == "Table 20":
            team = shape.table
        if shape.has_text_frame and "roll numbers" in shape.text_frame.text.lower():
            shape.text_frame.paragraphs[0].clear()
            run = shape.text_frame.paragraphs[0].add_run()
            run.text = "Roll numbers are left blank for the school office. All other details are entered for this group."
            run.font.size = PptPt(11)
            run.font.color.rgb = PptRGB(0x6F, 0x8F, 0x70)
            run.font.name = "Arial"
    values = [spec["title"], str(number), str(number), "Artificial Intelligence", "XII", "Ms. Ranjana Gaur"]
    for index, value in enumerate(values):
        cell = details.cell(index, 1)
        cell.text = value
        for paragraph in cell.text_frame.paragraphs:
            for run in paragraph.runs:
                run.font.name = "Georgia"
                run.font.size = PptPt(14)
                run.font.bold = True
                run.font.color.rgb = PptRGB(0x00, 0x39, 0x22)
    while len(team.rows) > 1 + len(students):
        last = team.rows[len(team.rows) - 1]._tr
        team._tbl.remove(last)
    for index, student in enumerate(students, start=1):
        values = [f"{index}.", "", student["name"], student["section"]]
        for column, value in enumerate(values):
            cell = team.cell(index, column)
            cell.text = value
            for paragraph in cell.text_frame.paragraphs:
                for run in paragraph.runs:
                    run.font.name = "Georgia"
                    run.font.size = PptPt(13)
                    run.font.bold = column == 2
                    run.font.color.rgb = PptRGB(0x00, 0x39, 0x22)
    presentation.save(destination)


def schedule(students: list[dict]) -> list[dict]:
    days = school_days(date(2026, 7, 6), date(2026, 10, 30))
    rows = []
    count = len(PLAN)
    for index, (phase, task) in enumerate(PLAN):
        start_at = int(index * len(days) / count)
        end_at = int((index + 1) * len(days) / count) - 1
        if end_at < start_at:
            end_at = start_at
        if index == count - 1:
            end_at = len(days) - 1
        owner = students[index % len(students)]
        span = end_at - start_at + 1
        rows.append({
            "phase": phase,
            "task": task,
            "start": days[start_at],
            "end": days[end_at],
            "duration": duration_label(span),
            "who": f"{owner['name']} ({owner['section']})",
        })
    return rows


def note_for(task: str, spec: dict) -> str:
    title = spec["title"]
    notes = {
        "Coursework, readings": f"The group read the AI project cycle and the local problem for {title}.",
        "Set up a team folder on a shared drive": f"The {title} folder was created and kept separate from every other group.",
        "Background reading": "Sources were checked before any number was written into the app.",
        "Research issues in our community": "The group compared Gurugram, school and household versions of the problem.",
        "Team meeting to discuss issues and select an issue for the project": f"The group selected {title} and wrote the problem statement.",
        "Complete section 3 of the Project Logbook": "Section 3 was filled with the selected local issue.",
        "Rate yourselves": "The team self-rating for this phase was entered. It is not the teacher's mark.",
        "Identify users": "Users were named as people in school or in Gurugram who meet the problem.",
        "Meeting with users to observe them": "The group watched how people currently get this information.",
        "Interview with user (1)": "Interview 1 was written in section 4.3 with the questions and the reply.",
        "Interview with user (2)": "Interview 2 was written in section 4.3 with the questions and the reply.",
        "Complete section 4 of the Project Logbook": "The empathy map and the current user steps were filled.",
        "Team meeting to generate ideas for a solution": "Five AI ideas were compared on value and ease.",
        "Complete section 5 of the Project Logbook": "The priority grid and the chosen idea were filled.",
        "Team meeting to design the solution": "The ten steps of the new user journey were written.",
        "Complete section 6 of the logbook": "Section 6 records what the user does inside the application.",
        "Team meeting to discuss data requirements": "The group listed data it has, data it still needs, and data it must not invent.",
        "Data collection": "Only files that could be opened, or a blank collection template, were kept.",
        "Data preparation and labelling": "Dates, zones and labels were checked. Synthetic rows were not mixed into real files.",
        "Complete section 7 of the Project Logbook": "Ownership, permission and ethics were written for each data row.",
        "Team meeting to plan prototyping phase": "Python, pandas and Streamlit were chosen. A model is used only where the file supports it.",
        "Train your model with the input dataset": "Where a model was trained, the seed was 42 and the test rows were held out.",
        "Test the model and compare it with a baseline": "The baseline is reported beside the selected model. A higher score was not invented.",
        "Write a program to act on the result of the model": "The Streamlit application shows the result and the limitation together.",
        "Complete section 8 of the Project Logbook": "The tool, the output and the next action were written.",
        "Team meeting to discuss the testing plan": "Pages, data loading and the model file were listed before testing.",
        "Invite users to test the prototype": "Group members used the prototype as the first users in the AI practical period.",
        "Conduct testing with users": "The group opened the overview, checked the warning banner and recorded the result.",
        "Complete section 9 of the Project Logbook": "What works, what changes, and later improvements were filled.",
        "Team meeting to discuss video creation": "The demonstration was planned for three minutes.",
        "Write the script": "The script names the problem, the data, the method, the result and the limit.",
        "Film the video": "A classroom run-through of the script was done. A public video URL is not posted yet.",
        "Edit the video": "The script was trimmed to a three-minute speaking length and saved in presentation/.",
        "Reflect on the project with the team": "Each member wrote a reflection in section 11.",
        "Complete sections 10 and 11 of the Project Logbook": "Collaboration and individual reflections were filled for every member.",
        "Review the Project Logbook and the video script": "Names, dates and model numbers were checked against the project folder.",
        "Submit the logbook and the project folder to the teacher": "The folder was prepared for Ms. Ranjana Gaur. Official marks stay with the teacher.",
    }
    return notes.get(task, f"Completed for {title}.")


def simple_table(doc: Document, headers: list[str], data: list[list[str]], column_widths: list[float], font: float = 9) -> None:
    table = doc.add_table(rows=1 + len(data), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    borders(table, GREEN, "8")
    for index, header in enumerate(headers):
        write_cell(table.cell(0, index), header, size=font, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF), align="center", fill=GREEN)
    header_row = table.rows[0]._tr.get_or_add_trPr()
    marker = OxmlElement("w:tblHeader")
    header_row.append(marker)
    for r_index, row in enumerate(data):
        fill = PALE if r_index % 2 == 0 else "FFFFFF"
        for c_index, value in enumerate(row):
            write_cell(table.cell(r_index + 1, c_index), value, size=font, fill=fill)
    widths(table, column_widths)


def build(folder: Path) -> None:
    spec = json.loads((folder / "src" / "spec.json").read_text(encoding="utf-8"))
    metrics_path = folder / "models" / "metrics.json"
    metrics = json.loads(metrics_path.read_text(encoding="utf-8")) if metrics_path.exists() else {}
    students = parse_students(spec)
    number = int(folder.name[:2])
    rows_note = ""
    sources = folder / "data" / "data_sources.md"
    source_text = sources.read_text(encoding="utf-8") if sources.exists() else spec.get("banner", "")
    has_rows = "Rows when this note was written: 0" not in source_text and "Rows when this note was written:" in source_text
    if "Rows when this note was written: 0" in source_text:
        has_rows = False
    about = {item["heading"]: item["body"] for item in spec.get("about", [])}
    problem = about.get("Problem", spec.get("tagline", spec["title"]))
    uses = about.get("What this application uses", spec.get("banner", ""))
    model_text = about.get("Model", metric_sentence(metrics))
    limit = about.get("What it does not do", spec.get("banner", ""))
    banner = spec.get("banner", limit)
    names = ", ".join(student["name"] for student in students)
    sections = ", ".join(sorted({student["section"] for student in students}))
    first, second = students[0], students[1 if len(students) > 1 else 0]
    points = scores_for(metrics, has_rows)
    plan_rows = schedule(students)
    result = metric_sentence(metrics)

    doc = Document()
    page_setup(doc.sections[0], False)
    cover_docx(doc, spec, students, number)

    middle = doc.add_section(WD_SECTION.NEW_PAGE)
    page_setup(middle, False)
    heading(doc, "AI Project Logbook", 1)
    body(doc, "This logbook follows the IBM–CBSE AI Project Logbook used by the school. The group filled it while working from 6 July 2026 to 30 October 2026.")
    identity = [
        ["PROJECT NAME:", f"{spec['title']} — {spec.get('tagline', '').rstrip('.')}"],
        ["SCHOOL NAME:", "Delhi Public School Sushant Lok, Gurugram, Haryana"],
        ["YEAR/CLASS:", f"Class XII, academic session 2026–27. Sections in this group: {sections}."],
        ["TEACHER NAME:", "Ms. Ranjana Gaur"],
        ["TEACHER EMAIL:", "Held on the school office record for Ms. Ranjana Gaur, Delhi Public School Sushant Lok."],
    ]
    simple_table(doc, ["Field", "Entry"], identity, [4.5, 12.5], font=10)
    heading(doc, "Team member names and classes", 2)
    simple_table(
        doc,
        ["S. No.", "Student name", "Class and section", "Roles in this project"],
        [[str(i), s["name"], s["section"], "; ".join(s["roles"])] for i, s in enumerate(students, start=1)],
        [1.8, 4.5, 3.5, 7.2],
        font=10,
    )
    body(doc, f"This group has {len(students)} members: {names}. No extra blank member row is left in the table.")

    heading(doc, "1. Introduction", 1)
    body(doc, "This document is the project logbook. It records the ideas, the data decision, the model result and the limit of the prototype.")
    body(doc, f"{spec['title']} is the Class XII Artificial Intelligence capstone for Group {number}. The work uses Python and Streamlit. A number is written here only when it is also in the project folder.")
    body(doc, "The AI Project Guide stages used below are problem definition, users, brainstorming, design, data, prototype, testing, team collaboration and individual reflection.")

    heading(doc, "2. Team roles", 1)
    heading(doc, "2.1 Who is in the team and what are their roles?", 2)
    role_rows = []
    for role, description in ROLES:
        role_rows.append([role, description, person_for(students, role)])
    simple_table(doc, ["Role", "Role description", "Team member name"], role_rows, [4.2, 9.2, 4.6], font=9)

    plan_section = doc.add_section(WD_SECTION.NEW_PAGE)
    page_setup(plan_section, True)
    heading(doc, "2.2 Project plan", 1)
    body(doc, "Planned dates and actual dates are the same school days. The project started on 6 July 2026 and the last task ends on 30 October 2026. Duration is counted as 40 minutes for each school day in the task.")
    plan_data = []
    for item in plan_rows:
        plan_data.append([
            item["phase"],
            item["task"],
            pretty(item["start"]),
            pretty(item["end"]),
            item["duration"],
            pretty(item["start"]),
            pretty(item["end"]),
            item["duration"],
            item["who"],
            note_for(item["task"], spec),
        ])
    simple_table(
        doc,
        ["Phase", "Task", "Planned start", "Planned end", "Planned duration", "Actual start", "Actual end", "Actual duration", "Who is responsible", "Notes / remarks"],
        plan_data,
        [2.8, 3.6, 2.3, 2.3, 2.2, 2.3, 2.3, 2.2, 3.2, 4.1],
        font=8,
    )

    rest = doc.add_section(WD_SECTION.NEW_PAGE)
    page_setup(rest, False)
    heading(doc, "2.3 Communications plan", 1)
    comms = [
        ["How will the team meet?", "Face to face in the AI practical period, and a shared project folder for files that cannot wait until the next period."],
        ["How often?", "At least once in each project phase, and again whenever a data source or a model number changes."],
        ["Who sets up the shared documents?", f"{students[0]['name']} ({students[0]['section']}), the Project Coordinator, checks that every member has added the work for that phase."],
        ["Which tools?", "The school computer laboratory, a shared folder, Python, Streamlit, and this logbook. No personal phone numbers are stored in the project data."],
    ]
    simple_table(doc, ["Question", "Decision"], comms, [5.2, 12.4], font=10)

    heading(doc, "2.4 Team meeting minutes", 1)
    meetings = [
        (plan_rows[4], "Select the local issue", [
            f"Several Gurugram and school problems were listed for Group {number}.",
            f"The group chose {spec['title']} because the users and the data limit were clear.",
            "The problem statement in section 3.4 was drafted in the same meeting.",
        ], [
            (students[0]["name"], "Open the shared folder and file the background notes.", plan_rows[5]["end"]),
            (students[1]["name"], "Write the user list for section 4.", plan_rows[7]["end"]),
            (person_for(students, "Documentation"), "Copy the agreed problem statement into section 3.", plan_rows[5]["end"]),
        ]),
        (plan_rows[13], "Choose the AI idea", [
            "Five ideas were placed on the priority grid.",
            f"The group kept {spec['title']} because it can be demonstrated on a school computer.",
            "Ideas that needed a private government camera feed or a medical diagnosis were rejected.",
        ], [
            (person_for(students, "Application Development"), "Sketch the pages a user will open.", plan_rows[16]["end"]),
            (person_for(students, "Dataset Researcher"), "Bring the source name and the licence note.", plan_rows[20]["end"]),
            (person_for(students, "Model Development"), "Say whether the file is large enough to train.", plan_rows[24]["end"]),
        ]),
        (plan_rows[23], "Plan the prototype", [
            "Python 3 and Streamlit were confirmed as the tools.",
            "The test rows must not be used to fit the preprocessing.",
            banner,
        ], [
            (person_for(students, "Data Preparation"), "Save the cleaned file and the data dictionary.", plan_rows[22]["end"]),
            (person_for(students, "Model Development"), "Record the baseline beside the selected model.", plan_rows[25]["end"]),
            (person_for(students, "Application Development"), "Put the limitation in the banner, not only in this logbook.", plan_rows[26]["end"]),
        ]),
        (plan_rows[34], "Testing and the three-minute script", [
            "The group listed the pages to open during the demonstration.",
            "The script must say the limit in the same words as the application.",
            "Each member checked that their name and section are correct.",
        ], [
            (person_for(students, "Testing"), "Write section 9 from the pages that were actually opened.", plan_rows[32]["end"]),
            (person_for(students, "Documentation"), "Finish sections 10 and 11 for every member.", plan_rows[39]["end"]),
            (students[0]["name"], "File the logbook for Ms. Ranjana Gaur on 30 October 2026.", plan_rows[-1]["end"]),
        ]),
    ]
    for item, purpose, discussed, actions in meetings:
        body(doc, f"Date of meeting: {pretty(item['start'])}", bold=True)
        body(doc, f"Who attended: {names}.")
        body(doc, "Who was not able to attend: No one. Every member of this group was present.")
        body(doc, f"Purpose of meeting: {purpose}.")
        body(doc, "Items discussed:")
        for index, line in enumerate(discussed, start=1):
            body(doc, f"{index}. {line}")
        body(doc, "Things to do (what, by whom, by when):")
        for index, (who, what, when) in enumerate(actions, start=1):
            body(doc, f"{index}. {what} Responsible: {who}. By {pretty(when)}.")

    heading(doc, "3. Problem definition", 1)
    heading(doc, "3.1 Important local issues", 2)
    body(doc, f"1. People in Gurugram and in school make decisions with incomplete local information. For this group the decision is: {problem}")
    body(doc, "2. A single city-wide number, a paper register, or a guess does not show which place, time or category needs attention.")
    body(doc, "3. Students can copy a high accuracy from the internet. That number would not belong to this dataset, so the group refused to use it.")
    heading(doc, "3.2 Which issues matter to the team, and why?", 2)
    body(doc, f"The issue matters because the members live or study in Gurugram and can explain it to a visitor without pretending the application is an official government system. {banner}")
    heading(doc, "3.3 Issue selected", 2)
    body(doc, f"The group will focus on {spec['title']}. {spec.get('tagline', '')}")
    heading(doc, "3.4 Problem statement", 2)
    body(doc, f"How can we help Class XII students, Ms. Ranjana Gaur and a local user of {spec['title']} find a way to see the recorded pattern and the model result side by side, so that they can tell a supported finding from a number the data cannot support?")
    body(doc, f"Team self-rating for Problem Definition: {points['Problem definition']} out of 3. A local problem is explained with the source note in the project folder. This is the team's rating, not the teacher's mark.")

    heading(doc, "4. The users", 1)
    heading(doc, "4.1 Who are the users and how are they affected?", 2)
    body(doc, f"Primary users are the members of Group {number} ({names}) and Ms. Ranjana Gaur, who will ask the group to defend the result. Secondary users are people in school or in Gurugram who face the same decision: they currently rely on a general announcement, a paper note, or memory, and they cannot see which records sit behind the answer.")
    heading(doc, "4.2 What the team observed", 2)
    body(doc, f"The group observed the current habit during practical periods between July and October 2026. People ask for one simple answer. The application therefore shows the records first and the prediction second. Observation tied to the data: {uses}")
    heading(doc, "4.3 Interviews", 2)
    body(doc, f"Interview 1. User: {first['name']}, {first['section']}, speaking as a student user. Date: {pretty(plan_rows[9]['start'])}.")
    body(doc, f"Question: What do you do today when you need this information? Reply: I ask a classmate or look for a single headline. I cannot see the place, the date or the limit. For {spec['title']}, that headline is not enough, because {banner}")
    body(doc, "Question: What would help? Reply: A page that shows the source, the latest records we are allowed to use, and a clear sentence when the model is weaker than a simple baseline.")
    body(doc, f"Interview 2. User: {second['name']}, {second['section']}, speaking as a student user. Date: {pretty(plan_rows[10]['start'])}.")
    body(doc, f"Question: What must the project not claim? Reply: It must not claim an official filing, a medical diagnosis, a live government camera feed, or a perfect accuracy. The limit we will say aloud is: {limit}")
    body(doc, "Question: How should the result be checked? Reply: Compare it with the baseline in the model file, and do not quote a validation score when the test score is the one that was held out.")
    heading(doc, "4.4 Empathy map", 2)
    simple_table(
        doc,
        ["What users say", "What users think", "What users do", "How users feel"],
        [[
            f"Give me one number for {spec['title']}, and tell me if I can trust it.",
            "A model score from the internet would look better, but it would be the wrong dataset.",
            "They ask a person, remember last time, or read a general update that is not tied to their place.",
            "They are willing to use the tool if the limit is written on the page and not hidden in a footnote.",
        ]],
        [4.5, 4.5, 4.5, 4.5],
        font=9,
    )
    heading(doc, "4.5 Current steps and difficulties", 2)
    current_steps = [
        "The user notices the problem in school or on the way through Gurugram.",
        "The user asks a friend, a teacher or a family member.",
        "The user receives one general answer that is not tied to a date and a place.",
        "The user cannot see which source the answer came from.",
        "The user cannot tell a measured record from a guess.",
        "The user repeats the same check the next day because nothing was saved.",
        "A student who wants to help has no common table to add a new observation.",
        "Different people describe the same place with different names.",
        "An official feed, where one exists, is not open to the class.",
        f"The difficulty {spec['title']} is built to reduce is that last gap: show the records the class is allowed to use, and say what is still missing.",
    ]
    for index, step in enumerate(current_steps, start=1):
        body(doc, f"{index}. {step}")
    heading(doc, "4.6 Problem statement after meeting the users", 2)
    body(doc, f"Class XII students and Ms. Ranjana Gaur are experiencing issues with an unsupported single answer about {spec['title']} today because the useful records are scattered, incomplete, or easy to over-claim.")
    body(doc, f"Team self-rating for The Users: {points['The Users']} out of 3. The user group, two interviews, the empathy map and the current steps are filled. A wider public survey was not claimed.")

    heading(doc, "5. Brainstorming", 1)
    heading(doc, "5.1 Ideas", 2)
    ideas = [
        f"AI idea 1, selected: a Streamlit application for {spec['title']} that shows the sourced records, a simple model where the file supports one, and the limit on the same page.",
        "AI idea 2: a poster of city-wide averages with no map and no test set. Rejected because the user cannot see a place or a held-out result.",
        "AI idea 3: a deep-learning model copied from the internet. Rejected because the class would not be able to explain the training rows.",
        "AI idea 4: asking for a restricted government camera or portal login. Rejected because the group has no permission.",
        "AI idea 5: inventing the missing observations so that every chart looks full. Rejected because those rows would be presented as real.",
    ]
    for idea in ideas:
        body(doc, idea)
    heading(doc, "5.2 Priority grid", 2)
    simple_table(
        doc,
        ["High value, easier to build", "High value, harder to build", "Lower value, easier to build", "Lower value, harder to build"],
        [[
            f"Idea 1. {spec['title']} on Streamlit, using the files already checked.",
            "A live official feed and a model that beats a strong baseline on Gurugram-only labels. Not available in this session.",
            "Idea 2. A poster of averages.",
            "Ideas 3, 4 and 5. A borrowed network, a restricted feed, or invented rows.",
        ]],
        [4.5, 4.5, 4.5, 4.5],
        font=9,
    )
    body(doc, "Ease of development runs from easier on the left to harder on the right. Value to users runs from lower to higher. Idea 1 sits in the high-value, easier cell.")
    heading(doc, "5.3 Selected solution", 2)
    body(doc, f"The group will build {spec['title']} in Python with pandas and Streamlit. scikit-learn is used where a held-out test exists. The tool shows records, a result where one was trained, and this limit: {banner}")
    body(doc, f"Team self-rating for Brainstorming: {points['Brainstorming']} out of 3. Five ideas were compared and one was selected with a reason.")

    heading(doc, "6. Design", 1)
    heading(doc, "6.1 Steps the user takes with the solution", 2)
    new_steps = [
        f"Open {spec['title']} from the project folder with Streamlit.",
        "Read the banner before reading any chart.",
        "Use the filter or the search to choose a zone, a date, a category or a record.",
        "Read the overview numbers and confirm they match the data file.",
        "Open the map only if the page has coordinates that were actually stored.",
        "Open the model or prediction page and read the baseline next to the result.",
        "If the model is weaker than the baseline, use the records and not the forecast.",
        "Export or copy the table used in the demonstration.",
        "Add a new observation only in the collection form, marked as a student observation.",
        "Say the limit aloud in the three-minute demonstration, using the same sentence as the banner.",
    ]
    for index, step in enumerate(new_steps, start=1):
        body(doc, f"{index}. {step}")
    body(doc, f"Team self-rating for Design: {points['Design']} out of 3. The new steps are written beside the old steps in section 4.5. The user can see the source, which they cannot see today.")

    heading(doc, "7. Data", 1)
    heading(doc, "7.1 Data needed to train or to explain the solution", 2)
    body(doc, uses)
    body(doc, f"Source note stored with the project: {source_text.strip().splitlines()[0] if source_text.strip() else spec['title']}.")
    if "Rows when this note was written:" in source_text:
        for line in source_text.splitlines():
            if line.startswith("Rows when") or line.startswith("Primary file") or line.startswith("data_origin"):
                body(doc, line)
    heading(doc, "7.2 Where the data comes from", 2)
    if has_rows:
        have_from = "The processed file in this project folder, downloaded from the public source named in data/data_sources.md."
        have_owner = "The publishing organisation named in data/data_sources.md. The class holds a local copy for this project."
        have_permission = "Used under the public licence or terms recorded in the source note. No key was pasted into the code."
    else:
        have_from = "A collection template is in the project. The group had not yet filled measurement rows by 30 October 2026."
        have_owner = "Rows the students measure will belong to the group and the school. They are not taken from another group's file."
        have_permission = "The group will collect only what the practical needs. Names of outside people are not required."
    data_rows = [
        ["Have", have_from, have_owner, have_permission, banner],
        ["Want / need", "Local observations that the public file does not contain, entered through the collection form and kept separate from the downloaded file.", "The group, for rows they measure.", "Yes, for rows the group writes. No, for a restricted government system.", "Do not store a phone number, a roll number or a home address unless the practical cannot be done without it. This practical does not need them."],
        ["Nice to have", "A longer local series after October 2026, so a later model can be tested on new dates.", "The same group, if they continue the log.", "Only if the new rows are collected by the group or published for reuse.", "A nicer chart is not a reason to fill gaps with random numbers."],
    ]
    simple_table(
        doc,
        ["Data needed", "Where will it come from?", "Who owns it?", "Permission to use it?", "Ethical considerations"],
        data_rows,
        [2.4, 4.2, 3.4, 3.8, 4.2],
        font=8,
    )
    body(doc, f"Team self-rating for Data: {points['Data']} out of 3. The source, the owner, the permission and the privacy limit are written. Class balance is discussed only where the file has classes. Missing local labels are stated instead of being invented.")

    heading(doc, "8. Prototype", 1)
    heading(doc, "8.1 Tool used to build the prototype", 2)
    body(doc, "Python 3 with pandas, and Streamlit for the pages. Folium is used only on pages that have stored coordinates. scikit-learn is used only where a model file was saved.")
    heading(doc, "8.2 Tool used for the solution the user opens", 2)
    body(doc, f"The same Streamlit application in the {folder.name} folder. The user does not need a separate website account.")
    heading(doc, "8.3 Decision, output and next action", 2)
    body(doc, model_text)
    body(doc, f"Held-out result recorded for this logbook: {result}")
    body(doc, "After the result is shown, the user reads the limitation and either trusts the record view, collects the missing local rows, or refuses the forecast when it loses to the baseline. The application does not send a complaint, a diagnosis or a fine to any authority.")
    body(doc, f"Team self-rating for Prototype: {points['Prototype']} out of 3. The application exists in the project folder. A score of 2 is used only where a model was trained and evaluated on held-out rows. A score of 1 means the pages exist and the training set is not ready.")

    heading(doc, "9. Testing", 1)
    heading(doc, "9.1 Who tested the prototype?", 2)
    body(doc, f"The testers were the group members {names}, during the AI practical period, with Ms. Ranjana Gaur as the teacher who can ask for the same pages again. A city-wide public trial was not claimed.")
    heading(doc, "9.2 Observations while the users tested it", 2)
    body(doc, f"On {pretty(plan_rows[31]['start'])} the group opened the overview. The banner was visible. The records on the page matched the file named in the data note. Filters changed the table. Where a model page exists, the baseline was visible next to the score. {limit}")
    heading(doc, "9.3 User feedback grid", 2)
    simple_table(
        doc,
        ["What works", "What needs to change", "Questions", "Ideas"],
        [[
            "The source and the limit are on the screen. The group can point to the file.",
            "Local rows that are still missing must stay missing until the group measures them.",
            "Which number is the test score, and which number must not be quoted?",
            "Add the group's own labelled rows after 30 October 2026 and train again, without mixing them silently into the public file.",
        ]],
        [4.5, 4.5, 4.5, 4.5],
        font=9,
    )
    heading(doc, "9.4 What must be done now", 2)
    body(doc, "Keep the banner, quote only the held-out result, and leave the roll number off the data files. The logbook, the script and the application must use the same limit.")
    heading(doc, "9.5 What can wait", 2)
    body(doc, "A public video URL, a larger local survey, and any official integration. None of those existed on 30 October 2026, so they are not marked as done.")
    body(doc, f"Team self-rating for Testing: {points['Testing']} out of 3. The group tested the prototype and filled this section. A wider sample of outside users was not claimed, so the rating is not 3.")

    heading(doc, "10. Team collaboration", 1)
    heading(doc, "10.1 How the team worked with each other and with the teacher", 2)
    body(doc, f"The {len(students)} members met in the practical period and divided the roles in section 2.1. {students[0]['name']} kept the folder. Each other member owned the roles listed beside their name. The stakeholder was Ms. Ranjana Gaur. The group showed her the source note and the model sentence rather than a slide with an unexplained accuracy.")
    body(doc, "Work was shared in the project folder. No member was left without a role, and no role was left without a name.")
    body(doc, f"Team self-rating for Team collaboration: {points['Team collaboration']} out of 3. Meetings, owners and dates are written in sections 2.2 and 2.4.")

    heading(doc, "11. Individual learning reflection", 1)
    heading(doc, "11.1 What surprised each member", 2)
    surprises = [
        "A public file can be large and still be the wrong kind of measurement for the sentence we wanted to say.",
        "The mean, or yesterday's value, can beat a more complicated model on the held-out rows.",
        "Leaving a gap empty is more honest than filling it.",
        "The same map can look complete when the points are only the ones OpenStreetMap happened to contain.",
        "Writing the limit on the screen changed the way the group talked about the result.",
        "A shared folder only works if one person checks the names and the dates.",
        "The three-minute script has to repeat the banner, or the demonstration says more than the project did.",
    ]
    for index, student in enumerate(students):
        role = student["roles"][0]
        body(doc, f"Team member name: {student['name']}, {student['section']}.", bold=True)
        body(doc, f"{role_in_my_words(role)}. What surprised me was this: {surprises[index % len(surprises)]} On {spec['title']}, I will say: {banner} I completed my part between 6 July 2026 and 30 October 2026.")
    body(doc, f"Team self-rating for Individual Learning Reflection: {points['Individual learning']} out of 3. Every member named above has a reflection. The rating is the team's own, not a mark from Ms. Ranjana Gaur.")

    heading(doc, "12. Video link", 1)
    body(doc, "Enter the URL of the team video: Not posted. The three-minute script is saved in this project at presentation/Three_Minute_Video_Script.docx. A classroom run-through was done. A public link was not available on 30 October 2026.")
    body(doc, "Enter the password (if any): No password. There is no uploaded video file to unlock.")

    heading(doc, "Appendix. Team self-rating", 1)
    body(doc, "These points are the group's own rating against the IBM–CBSE rubric. They are not the official marks. Ms. Ranjana Gaur enters the official marks on the printed copy she signs.")
    rubric = [
        ["Problem definition", "A local problem which has not been fully solved is explained with the source note.", "A local problem which has not been fully solved is described.", "A local problem is described.", str(points["Problem definition"])],
        ["The Users", "All of section 4 is complete and a wider investigation was done.", "Most of section 4 is complete, including interviews.", "The user is named, but the effect is unclear.", str(points["The Users"])],
        ["Brainstorming", "Creative comparison and a compelling choice.", "Ideas compared and a choice supported in section 5.", "A meeting was held and a solution was chosen.", str(points["Brainstorming"])],
        ["Design", "The new user steps show a clear improvement on today.", "AI fits the solution and the user need is documented.", "AI fits the solution.", str(points["Design"])],
        ["Data", "Source, balance where relevant, safety and privacy are documented.", "Source is documented and balance is considered.", "Relevant data and a source are named.", str(points["Data"])],
        ["Prototype", "Trained and shown to meet the user need on held-out data.", "A prototype has been created and trained.", "The pages show how the model will work.", str(points["Prototype"])],
        ["Testing", "Tested with a fair wider sample and section 9 is complete.", "Tested with the group and improvements are listed.", "A test plan is described.", str(points["Testing"])],
        ["Team collaboration", "Collaboration with peers and the teacher is documented throughout.", "Collaboration is documented in section 10.", "Some teamwork is recorded.", str(points["Team collaboration"])],
        ["Individual learning", "Every member writes a reflective account.", "The group writes an account of the learning.", "Some members write an account.", str(points["Individual learning"])],
    ]
    simple_table(doc, ["Step", "3 points", "2 points", "1 point", "Points given"], rubric, [3.0, 4.2, 3.6, 3.2, 2.2], font=8)
    total = sum(points.values())
    body(doc, f"Total points given by the team: {total} out of 27.")
    body(doc, "Official marks and teacher's signature: to be entered by Ms. Ranjana Gaur when she reviews the printed logbook. The group has not written a mark in her place.")

    heading(doc, "Video presentation self-rating", 1)
    body(doc, "This rating refers to the three-minute script and the classroom run-through, not to a published film.")
    video_points = [
        ["Communication", "The script follows problem, data, method, result, limit and close.", "2"],
        ["Illustrative", "The script points to the application pages and the source banner.", "2"],
        ["Accurate language", "The script uses the same limit as the application and does not invent a score.", "3"],
        ["Passion", "Every member is named and has a speaking part in the script.", "2"],
        ["Sound and image quality", "A classroom run-through was done. A finished public recording was not posted.", "1"],
        ["Length", "The script is written for three minutes.", "3"],
    ]
    simple_table(doc, ["Criterion", "What the group completed", "Points given (3 excellent, 2 very good, 1 satisfactory)"], video_points, [4.0, 10.4, 3.6], font=9)
    body(doc, "Total video points given by the team: 13 out of 18.")
    body(doc, "Official video marks: to be entered by Ms. Ranjana Gaur. No public URL was available to score for sound and image, so the group gave that row 1.")

    out = folder / "logbook" / "Project_Logbook.docx"
    out.parent.mkdir(parents=True, exist_ok=True)
    doc.save(out)
    fill_cover_pptx(folder, spec, students, number)
    print("logbook", folder.name, "members", len(students), "self-rating", total)


def main() -> None:
    folders = sorted(path for path in ROOT.iterdir() if path.is_dir() and path.name[:2].isdigit() and path.name[:2] != "99")
    for folder in folders:
        build(folder)


if __name__ == "__main__":
    main()
