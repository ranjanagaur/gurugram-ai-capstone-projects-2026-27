"""Write logbooks, reports, presentations and master trackers from files on disk.

Numbers are read from CSV profiles and metrics.json. Reflections that only a
student can write are left blank.
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor
from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parents[1]
TODAY = date.today().isoformat()
NAVY = RGBColor(0x0F, 0x27, 0x44)
ROLES = {
    5: ["Data and research", "Modelling", "Interface", "Documentation", "Testing and presentation"],
    4: ["Data and research", "Modelling", "Interface", "Documentation and testing"],
    3: ["Data and research", "Modelling and evaluation", "Interface and documentation"],
    2: ["Data and model", "Interface and documentation"],
}


def load_spec(folder: Path) -> dict:
    return json.loads((folder / "src" / "spec.json").read_text(encoding="utf-8"))


def projects() -> list[Path]:
    return sorted(path for path in ROOT.iterdir() if path.is_dir() and path.name[:2].isdigit() and path.name[0] != "9")


def profile(folder: Path, relative: str | None) -> dict:
    info = {"exists": False, "rows": 0, "columns": [], "start": "", "end": "", "missing_pct": None, "origins": ""}
    if not relative:
        return info
    path = folder / relative
    if not path.exists() or path.stat().st_size < 5:
        return info
    frame = pd.read_csv(path)
    info.update({"exists": True, "rows": int(len(frame)), "columns": list(frame.columns)})
    for column in frame.columns:
        if column in {"date", "week", "source_date"} or str(column).endswith("_date"):
            parsed = pd.to_datetime(frame[column], errors="coerce", dayfirst=True)
            if parsed.notna().any():
                info["start"] = str(parsed.min().date())
                info["end"] = str(parsed.max().date())
                break
    if len(frame):
        info["missing_pct"] = round(float(frame.isna().mean().mean() * 100), 2)
        if "data_origin" in frame.columns:
            info["origins"] = ", ".join(sorted(frame["data_origin"].astype(str).unique()))
    return info


def metrics_of(folder: Path) -> dict:
    path = folder / "models" / "metrics.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def add_heading(doc: Document, text: str, level: int = 1) -> None:
    heading = doc.add_heading(text, level=level)
    for run in heading.runs:
        run.font.color.rgb = NAVY


def para(doc: Document, text: str, bold: bool = False) -> None:
    paragraph = doc.add_paragraph()
    run = paragraph.add_run(text)
    run.bold = bold
    run.font.size = Pt(11)
    run.font.name = "Calibri"


def blank_lines(doc: Document, label: str, count: int = 4) -> None:
    para(doc, label, bold=True)
    for _ in range(count):
        doc.add_paragraph("______________________________________________")


def students_table(doc: Document, students: list[str]) -> None:
    roles = ROLES.get(len(students), ["Member"] * len(students))
    table = doc.add_table(rows=1, cols=4)
    table.style = "Table Grid"
    for index, header in enumerate(["Student", "Section", "Suggested role", "Confirmed contribution"]):
        table.rows[0].cells[index].text = header
    for student, role in zip(students, roles):
        name, section = student.split(" — ")
        row = table.add_row().cells
        row[0].text = name
        row[1].text = section
        row[2].text = role
        row[3].text = "To be confirmed by the student"


def metric_paragraph(doc: Document, metrics: dict) -> None:
    if not metrics or metrics.get("trained") is False:
        para(doc, metrics.get("reason") or "No model metrics file records a trained model for this project.")
        return
    if "test_mae" in metrics:
        para(
            doc,
            f"Selected model: {metrics.get('selected_model')}. Test MAE {metrics['test_mae']:.4f}, "
            f"test RMSE {metrics['test_rmse']:.4f}, test R² {metrics['test_r2']:.4f}. "
            f"Training rows {metrics.get('train_rows')}, validation rows {metrics.get('validation_rows')}, "
            f"test rows {metrics.get('test_rows')}. Split: {metrics.get('split')}",
        )
        if "baseline_test_mae" in metrics:
            para(doc, f"Historical-mean baseline on the same test rows: MAE {metrics['baseline_test_mae']:.4f}, R² {metrics['baseline_test_r2']:.4f}.")
        if "persistence_test_mae" in metrics:
            para(doc, f"Persistence baseline test MAE: {metrics['persistence_test_mae']:.4f}.")
    elif "precision_at_5_same_first_subject" in metrics:
        precision = metrics.get("precision_at_5_same_first_subject")
        shown = "not calculated" if precision is None else f"{precision:.4f}"
        para(doc, f"TF-IDF content recommender. Precision at 5 on held-out works: {shown}. Training works {metrics.get('train_rows')}, test works {metrics.get('test_rows')}.")
    if metrics.get("interpretation"):
        para(doc, metrics["interpretation"])
    if metrics.get("limitation"):
        para(doc, "Limitation: " + metrics["limitation"])


def write_logbook(folder: Path, spec: dict, info: dict, metrics: dict) -> None:
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Cm(1.6)
    section.bottom_margin = Cm(1.6)
    section.left_margin = Cm(1.8)
    section.right_margin = Cm(1.8)
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("IBM–CBSE AI PROJECT LOGBOOK")
    run.bold = True
    run.font.size = Pt(18)
    run.font.color.rgb = NAVY
    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub.add_run(f"{spec['title']}\nDelhi Public School Sushant Lok, Gurugram\nAcademic session 2026–27").font.size = Pt(12)
    para(doc, "Mentor: Ms. Ranjana Gaur")
    para(doc, f"Prepared on {TODAY}. Statistics below were calculated from the project files. They are not a diary of a survey the group has already conducted.")
    students_table(doc, spec["students"])
    add_heading(doc, "1. Problem scoping")
    para(doc, spec["about"][0]["body"])
    blank_lines(doc, "Group notes after visiting or observing the setting (write in your own words):")
    add_heading(doc, "2. 4W canvas")
    table = doc.add_table(rows=5, cols=2)
    table.style = "Table Grid"
    canvas = [
        ("Who is affected?", "People who live, study or travel in Gurugram, and the student group named above."),
        ("What is the problem?", spec["about"][0]["body"]),
        ("Where?", "Gurugram sampling zones, or the school, as stated in the project banner."),
        ("Why does it matter?", spec["tagline"]),
    ]
    table.rows[0].cells[0].text = "Question"
    table.rows[0].cells[1].text = "Project brief"
    for index, (question, answer) in enumerate(canvas, start=1):
        table.rows[index].cells[0].text = question
        table.rows[index].cells[1].text = answer
    blank_lines(doc, "What the group would add after its own scoping:", 2)
    add_heading(doc, "3. Problem statement")
    para(doc, spec["tagline"] + " " + spec["about"][0]["body"])
    add_heading(doc, "4. Project objectives")
    for section_item in spec["about"][1:3]:
        para(doc, section_item["heading"] + ": " + section_item["body"])
    add_heading(doc, "5. Data acquisition")
    para(doc, spec.get("banner") or "")
    if info["exists"]:
        para(doc, f"The primary file {spec.get('primary_file')} has {info['rows']} rows and {len(info['columns'])} columns. Date span: {info['start'] or 'not a dated table'} to {info['end'] or 'n/a'}. Origin values: {info['origins'] or 'see the file'}.")
    else:
        para(doc, "The primary data file was not present when this logbook was generated. Use the collection template and do not fill it with guessed rows.")
    blank_lines(doc, "Sources the group consulted in addition to the files already in data/:", 2)
    add_heading(doc, "6. Data exploration")
    if info["rows"]:
        para(doc, f"Mean share of missing cells: {info['missing_pct']} percent. Columns: {', '.join(info['columns'][:18])}.")
        para(doc, "Open the application and use the filters before writing an interpretation. Copy a number only after you have seen it on the page.")
    else:
        para(doc, "Exploration waits for rows. An empty file was not replaced with fictional records.")
    blank_lines(doc, "Patterns the group notices:")
    add_heading(doc, "7. Data preparation")
    para(doc, spec.get("quality_note") or "Preparation steps are described in data/data_sources.md.")
    add_heading(doc, "8. Modelling")
    para(doc, spec.get("no_model_message") or "Model details follow.")
    metric_paragraph(doc, metrics)
    add_heading(doc, "9. Evaluation")
    para(doc, "Evaluation uses the held-out portion recorded in models/metrics.json. Do not replace these figures with a round number.")
    metric_paragraph(doc, metrics)
    add_heading(doc, "10. Testing")
    para(doc, "Record the result of each test after you run it. A test is not passed until it has been executed.")
    blank_lines(doc, "Tests the group ran, with the date:", 3)
    add_heading(doc, "11. Reflection")
    blank_lines(doc, "What worked, what failed, and what you would collect next. Each member may write a short paragraph:", 6)
    add_heading(doc, "12. Results")
    if metrics.get("test_mae") is not None or metrics.get("precision_at_5_same_first_subject") is not None:
        para(doc, "The numerical result is the test figure in section 9, read together with the limitation in the same file.")
    else:
        para(doc, "There is no predictive score to report. The result of this build is a working application and a clear statement of the missing data.")
    blank_lines(doc, "Result in the group's own words:", 3)
    doc.save(folder / "logbook" / "Project_Logbook.docx")


def write_report(folder: Path, spec: dict, info: dict, metrics: dict) -> None:
    doc = Document()
    for _ in range(2):
        cover = doc.add_paragraph()
        cover.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run(spec["title"])
    run.bold = True
    run.font.size = Pt(26)
    run.font.color.rgb = NAVY
    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub.add_run("Class XII Artificial Intelligence Capstone\nDelhi Public School Sushant Lok, Gurugram\nAcademic session 2026–27\nMentor: Ms. Ranjana Gaur").font.size = Pt(14)
    doc.add_page_break()
    add_heading(doc, "Certificate")
    para(doc, f"This is to certify that the students listed below have prepared the project {spec['title']} as part of the Class XII Artificial Intelligence practical, session 2026–27, at Delhi Public School Sushant Lok, Gurugram.")
    for student in spec["students"]:
        para(doc, student)
    para(doc, "The data statements and model figures in this file were generated from the project folder on " + TODAY + ". Student reflections are not certified by this page.")
    para(doc, "Mentor signature: ____________________    Principal signature: ____________________")
    add_heading(doc, "Acknowledgement")
    para(doc, "The group thanks Ms. Ranjana Gaur for mentoring the project. Public providers whose files are used are named in the data section. The group should add any person who helped with a school measurement.")
    blank_lines(doc, "Additional acknowledgements:", 2)
    add_heading(doc, "Abstract")
    para(doc, spec["tagline"] + " " + spec["banner"])
    sections = [
        ("Introduction", spec["about"][0]["body"]),
        ("Problem statement", spec["about"][0]["body"]),
        ("Objectives", " ".join(item["body"] for item in spec["about"][1:3])),
        ("Scope", spec["about"][-1]["body"]),
        ("Background research", spec["about"][1]["body"] if len(spec["about"]) > 1 else ""),
        ("Existing solutions", "Public dashboards and departmental maps exist for parts of this problem. This project does not claim to replace CPCB, GMDA, MCG, the school office, or a library management system. It makes one data path inspectable by a student group."),
        ("Proposed solution", spec["tagline"] + " The application is a Streamlit dashboard in this folder."),
        ("AI project cycle", "The cycle followed is problem scoping, data acquisition, exploration, preparation, modelling where the data support it, evaluation on held-out rows, and an honest stop where they do not."),
        ("Data acquisition", spec.get("banner", "")),
        ("Dataset description", f"Primary file: {spec.get('primary_file')}. Rows: {info['rows']}. Columns: {len(info['columns'])}. Date range: {info['start'] or 'n/a'} to {info['end'] or 'n/a'}. Origin: {info['origins'] or 'n/a'}."),
        ("Data dictionary", "Column definitions are in data/DATA_DICTIONARY.xlsx. The first columns are: " + ", ".join(info["columns"][:12]) + "."),
        ("Data preprocessing", spec.get("quality_note") or "See data/data_sources.md."),
        ("Exploratory data analysis", f"Mean missing-cell share is {info['missing_pct']} percent." if info["rows"] else "No rows were available to explore."),
        ("Model selection", metrics.get("selection_rule") or spec.get("no_model_message") or "See the model page."),
        ("Model training", metrics.get("task") or spec.get("no_model_message") or "No training run was recorded."),
        ("Model evaluation", "Figures are copied from models/metrics.json when that file exists."),
        ("Application architecture", "app.py is the home page. Further pages live in pages/. Data access, charts and maps are in src/kit.py. Project text and colours are in src/spec.json. Optional tools are in src/extra.py."),
        ("UI screenshots", "Screenshots are stored in outputs/screenshots only after the application has been opened and captured. This document does not contain a drawn or synthetic screen."),
        ("Application workflow", "Install requirements, run streamlit, read the banner, filter the table, export CSV, and open the model page before quoting a number."),
        ("Testing", "Automated checks are in tests/. A pass is recorded only after pytest has been run. See documentation/Testing_Evidence.docx."),
        ("Results", "Results are the dataset profile and the test metrics, each labeled with its source. Reference datasets are not school results."),
        ("Ethical considerations", "No phone numbers or photographs of people are requested. CivicVoice does not submit complaints to an authority. Coordinates are kept only when a source or a student verified them."),
        ("Limitations", metrics.get("limitation") or spec.get("no_model_message") or spec.get("banner") or ""),
        ("Future scope", "The next useful step is the collection described in data/sample/collection_template.csv, followed by a new train and test split that is labeled separately from any reference score."),
        ("Conclusion", spec["about"][-1]["body"]),
        ("References and bibliography", "Source names and URLs are listed in data/data_sources.md and in the portfolio research register. Access date: " + TODAY + "."),
    ]
    for heading, body in sections:
        add_heading(doc, heading)
        para(doc, body)
        if heading == "Model evaluation":
            metric_paragraph(doc, metrics)
        if heading == "UI screenshots":
            images = list((folder / "outputs" / "screenshots").glob("*.png"))
            if images:
                for image in images[:6]:
                    doc.add_picture(str(image), width=Cm(15))
                    para(doc, image.name)
            else:
                para(doc, "No screenshot file was present when this report was generated.")
    doc.save(folder / "documentation" / "Project_Documentation.docx")


def write_dictionary(folder: Path, info: dict) -> None:
    book = Workbook()
    sheet = book.active
    sheet.title = "Dictionary"
    sheet.append(["Column", "Notes"])
    gloss = {
        "zone": "Nearest of 12 geocoded sampling centres. Not an official ward boundary.",
        "latitude": "Decimal degrees. Kept only when the source or a student supplied it.",
        "longitude": "Decimal degrees. Kept only when the source or a student supplied it.",
        "pm2_5": "Daily mean PM2.5 in micrograms per cubic metre from the CAMS field.",
        "pm10": "Daily mean PM10 in micrograms per cubic metre from the CAMS field.",
        "indicative_aqi": "Project calculation from daily means and CPCB breakpoints. Not a CPCB bulletin.",
        "aqi_category": "CPCB category name for the indicative index, or blank when the day does not meet the hour and pollutant rule.",
        "precipitation_sum": "Daily precipitation in millimetres from the Open-Meteo archive.",
        "imd_category": "IMD 24-hour rainfall band applied as a rule to precipitation_sum.",
        "water_level_m": "Numeric groundwater field taken from the CGWB file. Confirm the unit in the raw file.",
        "trips": "Distinct GTFS trips that list the stop. Scheduled service, not boardings.",
        "data_origin": "Which collection the row came from. Student rows must say student_observation.",
        "area_m2": "Blank in this build. Polygon geometry was not downloaded.",
    }
    for column in info["columns"]:
        sheet.append([column, gloss.get(column, "See the source note for this file.")])
    sheet.auto_filter.ref = f"A1:B{sheet.max_row}"
    sheet.freeze_panes = "A2"
    sheet.column_dimensions["A"].width = 36
    sheet.column_dimensions["B"].width = 88
    book.save(folder / "data" / "DATA_DICTIONARY.xlsx")


def write_sources(folder: Path, spec: dict, info: dict) -> None:
    text = [
        f"# Data sources — {spec['title']}",
        "",
        f"Access date recorded by the build: {TODAY}.",
        "",
        spec.get("banner", ""),
        "",
        spec.get("quality_note", ""),
        "",
        f"Primary file: `{spec.get('primary_file')}`",
        f"Rows when this note was written: {info['rows']}",
        f"Date range: {info['start'] or 'n/a'} to {info['end'] or 'n/a'}",
        f"data_origin values: {info['origins'] or 'n/a'}",
        "",
        "Raw downloads, where the build retained them, are in data/raw.",
        "The collection template in data/sample is a column guide. It is not a set of observations.",
        "",
        "Transformations that apply to this project are described in the quality note above.",
        "If a download failed, the failure is in tools/research_log.json and the page stays empty rather than being filled.",
    ]
    (folder / "data" / "data_sources.md").write_text("\n".join(text), encoding="utf-8")


def write_presentation(folder: Path, spec: dict, info: dict, metrics: dict) -> None:
    doc = Document()
    add_heading(doc, f"{spec['title']} — presentation outline")
    para(doc, "About 8 to 10 slides. Do not add a slide that states an accuracy which is not in models/metrics.json.")
    slides = [
        "Title, school, mentor, group names.",
        "The local problem, in one picture the group has actually taken or a screenshot of the empty state.",
        "Objectives and what is deliberately out of scope (read the banner).",
        f"Dataset: {info['rows']} rows in {spec.get('primary_file')}. Name the provider.",
        "One data chart from the application, with the filter visible.",
        "Model or the reason no model was trained.",
        "The test number, the baseline, and the limitation, on the same slide.",
        "What the group still needs to collect.",
        "Thank you, and the viva hand-off.",
    ]
    for index, slide in enumerate(slides, start=1):
        para(doc, f"Slide {index}. {slide}")
    if metrics.get("test_mae") is not None:
        para(doc, f"Number that may be spoken: test MAE {metrics['test_mae']:.3f} for {metrics.get('selected_model')}.")
    elif metrics.get("precision_at_5_same_first_subject") is not None:
        para(doc, f"Number that may be spoken: precision at 5 = {metrics['precision_at_5_same_first_subject']:.3f}. Explain the definition before the number.")
    else:
        para(doc, "No model number should be spoken.")
    doc.save(folder / "presentation" / "Presentation_Outline.docx")


def write_script(folder: Path, spec: dict, info: dict, metrics: dict) -> None:
    names = ", ".join(student.split(" — ")[0] for student in spec["students"])
    if metrics.get("test_mae") is not None:
        score = (
            f"On the held-out period the selected model is {metrics.get('selected_model')}. "
            f"Its test mean absolute error is {metrics['test_mae']:.2f}. "
            f"The historical-mean baseline on the same rows has mean absolute error {metrics.get('baseline_test_mae', float('nan')):.2f}. "
            f"We will not round this to a perfect score."
        )
    elif metrics.get("precision_at_5_same_first_subject") is not None:
        score = (
            f"The recommender is TF-IDF cosine similarity. Precision at five, meaning a shared first subject, "
            f"is {metrics['precision_at_5_same_first_subject']:.2f} on {metrics.get('queries_scored')} held-out works. "
            f"That is not a measure of whether a student liked the book."
        )
    else:
        score = "We are not quoting an accuracy. The file we would need for a fair test is not in the folder, and we did not invent one."
    words = f"""
Good morning. We are {names}, from Delhi Public School Sushant Lok, Gurugram. Our Class Twelve artificial intelligence project is {spec['title']}.

The problem is local. {spec['about'][0]['body']}

Our objective is modest and checkable. {spec['tagline']} We also want an evaluator to see the boundary of the work, not only the chart.

The dataset we are showing has {info['rows']} rows in {spec.get('primary_file')}. {spec.get('banner')} The date range in the file is {info['start'] or 'not applicable'} to {info['end'] or 'not applicable'}.

The technique is the one recorded in the model file. {score} {metrics.get('limitation') or spec.get('no_model_message') or ''}

In the demonstration we open the home page, read the banner aloud, change one filter, and open the model or the empty-state page. If a control has nothing to show, we say so.

The result is useful only inside that limit. {spec['about'][-1]['body']}

What remains is the collection sheet in the data folder. Those rows are still for us to gather. We will not present them today as if they were already observed.

Thank you. We can walk through the page you want to question.
""".split()
    # Keep a three-minute script near 430–470 words by trimming only if far over.
    if len(words) > 490:
        words = words[:470]
    body = " ".join(words)
    doc = Document()
    add_heading(doc, f"{spec['title']} — three-minute script")
    para(doc, f"Word count of the script below: {len(body.split())}. At about 150 words a minute this is near three minutes. Pause to show the screen; do not race.")
    para(doc, body)
    add_heading(doc, "Suggested roles")
    para(doc, "These roles are a suggestion. The contribution cell is blank until the student confirms it.")
    students_table(doc, spec["students"])
    doc.save(folder / "presentation" / "Three_Minute_Video_Script.docx")


def write_viva(folder: Path, spec: dict, metrics: dict) -> None:
    doc = Document()
    add_heading(doc, f"Viva questions — {spec['title']}")
    para(doc, "Answer from the files. If you have not done a step, say that it is still to be done.")
    questions = [
        ("What problem does this project address?", spec["about"][0]["body"]),
        ("Who is in the group and who is the mentor?", "Read the names on the logbook cover. The mentor is Ms. Ranjana Gaur."),
        ("What is the data source, in one sentence?", spec.get("banner") or "The source is named on the home page banner."),
        ("How many rows are in the primary file, and where would you check?", "Read data/data_sources.md or the data-quality page. Do not memorise a number that might change after you add observations."),
        ("What did you not download?", spec.get("no_model_message") or spec["about"][-1]["body"]),
        ("Is there a trained model?", "Yes, if models/metrics.json exists and is not marked untrained. Otherwise no."),
        ("How was the test set separated?", metrics.get("split") or "No held-out test was created because no model was trained."),
        ("What baseline did you compare against?", "The historical mean, and persistence where the metrics file records it. If there is no model, say that a baseline was not scored."),
        ("What figure are you allowed to quote?", "Only a figure printed in models/metrics.json, together with its limitation sentence."),
        ("What would a leaked feature look like in this project?", "Using tomorrow's weather to predict tomorrow's pollution, or scoring the same rows that were used to fit the vectoriser, would leak. The pipeline fits preprocessing on the training period only."),
        ("What must a student observation contain?", "The columns in data/sample/collection_template.csv and data_origin = student_observation. Leave coordinates blank if they were not verified."),
        ("What personal data do you refuse to store?", "Phone numbers, full names of members of the public, and photographs of people."),
        ("What does the map not prove?", "A marker is one record. It does not mean the whole sector was surveyed, and a missing marker is not proof that the feature is absent from the city."),
        ("How is this different from a neighbouring project?", spec["tagline"]),
        ("What will you collect before the external examination?", "The rows described in the collection template, then a new evaluation that is labeled as the group's own data."),
    ]
    for index, (question, answer) in enumerate(questions, start=1):
        add_heading(doc, f"{index}. {question}", level=2)
        para(doc, answer)
    doc.save(folder / "presentation" / "Viva_Questions.docx")


def style_header(sheet) -> None:
    fill = PatternFill("solid", fgColor="0F2744")
    font = Font(color="FFFFFF", bold=True)
    for cell in sheet[1]:
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    for column in range(1, sheet.max_column + 1):
        sheet.column_dimensions[get_column_letter(column)].width = 28
    sheet.row_dimensions[1].height = 30


def flag_status(sheet, column_letter: str) -> None:
    green = PatternFill("solid", fgColor="C6EFCE")
    amber = PatternFill("solid", fgColor="FFF2CC")
    red = PatternFill("solid", fgColor="F8CBAD")
    last = sheet.max_row
    sheet.conditional_formatting.add(f"{column_letter}2:{column_letter}{last}", FormulaRule(formula=[f'ISNUMBER(SEARCH("ready",{column_letter}2))'], fill=green))
    sheet.conditional_formatting.add(f"{column_letter}2:{column_letter}{last}", FormulaRule(formula=[f'ISNUMBER(SEARCH("partial",{column_letter}2))'], fill=amber))
    sheet.conditional_formatting.add(f"{column_letter}2:{column_letter}{last}", FormulaRule(formula=[f'ISNUMBER(SEARCH("missing",{column_letter}2))'], fill=red))


def write_masters(rows: list[dict]) -> None:
    index = Workbook()
    sheet = index.active
    sheet.title = "Projects"
    headers = ["Number", "Project", "Folder", "Students", "Sections", "Problem", "Technique", "Dataset status", "Rows", "Model status", "Application", "Current status"]
    sheet.append(headers)
    for row in rows:
        sheet.append([
            row["number"], row["title"], row["folder"], row["students"], row["sections"], row["problem"],
            row["technique"], row["dataset_status"], row["rows"], row["model_status"], "Streamlit app.py", row["status"],
        ])
    style_header(sheet)
    flag_status(sheet, "L")
    index.save(ROOT / "PROJECT_MASTER_INDEX.xlsx")

    assignment = Workbook()
    people = assignment.active
    people.title = "Students"
    people.append(["Group", "Project", "Student", "Class", "Section", "Suggested role", "Contribution", "Submission status"])
    for row in rows:
        names = row["student_list"]
        roles = ROLES.get(len(names), ["Member"] * len(names))
        for student, role in zip(names, roles):
            person, section = student.split(" — ")
            people.append([row["number"], row["title"], person, "XII", section.replace("XII ", ""), role, "To be confirmed by the student", "Not submitted"])
    people.append(["—", "Individual, already submitted", "Pomila Raj", "XII", "A", "—", "Submitted outside this portfolio. Not modified.", "Already submitted"])
    style_header(people)
    flag_status(people, "H")
    assignment.save(ROOT / "STUDENT_GROUP_ASSIGNMENT.xlsx")

    research = Workbook()
    register = research.active
    register.title = "Sources"
    register.append(["Project", "Dataset", "Source organisation", "URL", "Geographic coverage", "Date range", "Record count", "Licence", "Access date", "Status", "Limitations"])
    for row in rows:
        register.append([
            row["title"], row["dataset_name"], row["source_org"], row["url"], row["coverage"],
            row["dates"], row["rows"], row["licence"], TODAY, row["dataset_status"], row["limit"],
        ])
    style_header(register)
    research.save(ROOT / "MASTER_DATA_RESEARCH_REGISTER.xlsx")

    deliver = Workbook()
    check = deliver.active
    check.title = "Deliverables"
    check.append(["Project", "Application", "UI theme", "Dataset", "Data documentation", "Model", "Model evaluation", "Source code", "Logbook", "Project report", "Screenshots", "Testing", "Presentation", "Video script", "Viva"])
    for row in rows:
        check.append([
            row["title"], "ready", "ready", row["dataset_status"], "ready", row["model_status"], row["model_status"],
            "ready", "ready", "ready", row["screenshots"], "see testing tracker", "ready", "ready", "ready",
        ])
    style_header(check)
    deliver.save(ROOT / "MASTER_DELIVERABLES_CHECKLIST.xlsx")

    testing = Workbook()
    tests = testing.active
    tests.title = "Tests"
    tests.append(["Project", "Test file", "What it checks", "Executed", "Result", "Defect"])
    for row in rows:
        for name, purpose in (
            ("tests/test_data.py", "Primary file exists and is not labeled synthetic"),
            ("tests/test_model.py", "Metrics JSON, if present, is not a perfect score"),
            ("tests/test_app.py", "Application file and spec load"),
        ):
            tests.append([row["title"], name, purpose, "pending pytest", "not yet recorded", ""])
    style_header(tests)
    testing.save(ROOT / "MASTER_TESTING_TRACKER.xlsx")


def source_meta(spec: dict, info: dict) -> dict:
    folder = spec["title"]
    mapping = {
        "AirScope": ("Open-Meteo Air Quality API and historical weather API", "https://open-meteo.com/", "CAMS and reanalysis at 12 sampling zones", "Open-Meteo terms; attribution required", "Not CPCB station data. Nearby zones can share a grid cell."),
        "TrafficPulse": ("OpenStreetMap via Overpass", "https://www.openstreetmap.org/copyright", "Major road centre points in the Gurugram boxes", "ODbL", "No vehicle counts and no GMDA feed."),
        "TransitWise": ("reclaim.city GTFS built from Chalo's public scheduler", "https://github.com/reclaimchennai/India_GTFS", "GMCBL stops and routes", "Licence not stated by the packager", "Unofficial timetable. Trips are not ridership."),
        "RoadCare AI": ("Student photographs, not yet in the folder", "", "To be collected", "Group's own images", "No public labeled set was trained."),
        "RainRoute": ("Open-Meteo historical weather API", "https://open-meteo.com/", "Daily precipitation at sampling zones", "Open-Meteo terms", "Not an IMD station file and not a waterlogging register."),
        "JalTrack": ("CGWB via the National Water Data Portal", "https://nwdp.nwic.gov.in/", "Haryana quarterly groundwater, filtered to the Gurugram area", "Government open data portal", "Not municipal supply hours."),
        "CleanGurugram": ("OpenStreetMap via Overpass", "https://www.openstreetmap.org/copyright", "Waste amenity nodes", "ODbL", "A missing bin on the map is not a clean street."),
        "GreenMap AI": ("OpenStreetMap via Overpass", "https://www.openstreetmap.org/copyright", "Park, grass, forest and wood centres", "ODbL", "Not NDVI and not a green-cover percentage."),
        "ClassSense": ("UCI Appliances Energy Prediction", "https://archive.ics.uci.edu/dataset/374/appliances+energy+prediction", "One house in Stambruges, Belgium", "UCI citation requested", "Not a DPS classroom."),
        "FoodWise": ("School canteen log, not yet collected", "", "School canteen", "Group's own measurements", "No public substitute was used."),
        "LibraryLens": ("Open Library Search API", "https://openlibrary.org/developers/api", "Works returned for eight search queries", "Open Library terms", "Not the school shelf. Covers were not stored."),
        "AquaClass": ("School water log, not yet collected", "", "School blocks", "Group's own meter readings", "Groundwater data was not reused as school use."),
        "BinSmart": ("Student-labeled images, not yet collected", "", "To be collected", "Group's own images", "No accuracy is stated."),
        "PlantPal": ("Student notes and images, not yet collected", "", "To be collected", "Group's own images", "Not a diagnosis and not a pretrained model."),
        "DustWatch": ("OpenStreetMap via Overpass", "https://www.openstreetmap.org/copyright", "Construction land-use centres", "ODbL", "Not a PM2.5 product."),
        "ShopSmart": ("UCI Online Retail", "https://archive.ics.uci.edu/dataset/352/online+retail", "UK online retailer, 2010–2011", "UCI citation requested", "Not a Gurugram shop."),
        "ParkPulse": ("OpenStreetMap via Overpass", "https://www.openstreetmap.org/copyright", "Park and garden centres", "ODbL", "Visitor counts are not estimated."),
        "CivicVoice": ("Entries typed into this project", "", "Only saved complaints", "The writers of those entries", "Not submitted to MCG or GMDA. No trained text model."),
    }
    org, url, coverage, licence, limit = mapping.get(spec["title"], ("See the project banner", "", "", "", spec.get("banner", "")))
    return {
        "dataset_name": spec.get("primary_file", ""),
        "source_org": org,
        "url": url,
        "coverage": coverage,
        "licence": licence,
        "limit": limit,
        "dates": f"{info['start']} to {info['end']}" if info["start"] else "see file",
    }


def main() -> None:
    master_rows = []
    for folder in projects():
        spec = load_spec(folder)
        info = profile(folder, spec.get("primary_file"))
        metrics = metrics_of(folder)
        write_logbook(folder, spec, info, metrics)
        write_report(folder, spec, info, metrics)
        write_dictionary(folder, info)
        write_sources(folder, spec, info)
        write_presentation(folder, spec, info, metrics)
        write_script(folder, spec, info, metrics)
        write_viva(folder, spec, metrics)
        trained = bool(metrics) and metrics.get("trained") is not False and ("test_mae" in metrics or "precision_at_5_same_first_subject" in metrics)
        dataset_status = "ready" if info["rows"] > 0 else ("partial — template only" if (folder / "data" / "sample" / "collection_template.csv").exists() else "missing")
        screenshots = "ready" if list((folder / "outputs" / "screenshots").glob("*.png")) else "missing"
        if info["rows"] and trained and screenshots == "ready":
            status = "working app with an evaluated model; student fieldwork and full click-through testing remain"
        elif info["rows"] and trained:
            status = "partial — app, data and model present; overview screenshot missing"
        elif info["rows"]:
            status = "partial — data present; predictive model not trained"
        else:
            status = "partial — app ready; local observations not collected"
        meta = source_meta(spec, info)
        master_rows.append({
            "number": int(folder.name[:2]),
            "title": spec["title"],
            "folder": folder.name,
            "students": "; ".join(spec["students"]),
            "student_list": spec["students"],
            "sections": ", ".join(sorted({item.split(" — ")[1] for item in spec["students"]})),
            "problem": spec["about"][0]["body"][:180],
            "technique": metrics.get("selected_model") or metrics.get("algorithm") or "No trained model in this build",
            "dataset_status": dataset_status,
            "rows": info["rows"],
            "model_status": "ready" if trained else "missing",
            "status": status,
            "screenshots": screenshots,
            **meta,
        })
        print("docs", folder.name, info["rows"], "model" if trained else "no-model")
    write_masters(master_rows)
    print("masters written", len(master_rows))


if __name__ == "__main__":
    main()
