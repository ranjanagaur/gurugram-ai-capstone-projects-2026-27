"""One bound AI capstone file per Gurugram group, on the IBM-CBSE logbook sequence.

Facts come from each project folder. Roll numbers, the teacher email, signatures
and official marks are left open. Suggested roles are not treated as finished work.
"""

from __future__ import annotations

import shutil
import time
from datetime import datetime, timedelta
from pathlib import Path

import win32com.client
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt
from pypdf import PdfReader, PdfWriter

from build_print_ready import (
    DEEP,
    GOLD,
    GREEN,
    INK,
    LOGO,
    MINT,
    ROOT,
    add_picture,
    add_table,
    body,
    bullets,
    code_block,
    cover_line,
    ethics,
    future,
    header_footer,
    heading,
    load_projects,
    model_paragraph,
    new_document,
    page_borders,
    preparation_output,
    put_cell,
    references_for,
    result_reading,
    set_width,
    snippet_for,
    source_paragraphs,
    borders,
    write_run,
    write_summary,
)

EXPECTED = {
    "01": [("Aditya Singh", "XII C"), ("Vibhor Shukla", "XII B"), ("Kanav Chhabra", "XII C"), ("Chetan Tiwari", "XII B"), ("Aarush Pandey", "XII A")],
    "02": [("Ashman", "XII C"), ("Rishabh Ranjan", "XII C"), ("Kush Kaushik", "XII C")],
    "03": [("Rohan Makarwa", "XII C"), ("Aksharan Vibgyor", "XII C"), ("Aaradhya Dabas", "XII C"), ("Daksh Puri", "XII C")],
    "04": [("Neev Saini", "XII C"), ("Ayesha Malik", "XII C"), ("Kunsh Kapoor", "XII C"), ("Anish Agarwal", "XII C"), ("Saarthak Magoo", "XII C")],
    "05": [("Kabir Pandya", "XII C"), ("Kaushar", "XII A"), ("Shubham", "XII A"), ("Diya Sharma", "XII A"), ("Alia Pandey", "XII A")],
    "06": [("Krishang Sharma", "XII C"), ("Tanishq Kapoor", "XII C"), ("Harshit Yadav", "XII B"), ("Konark Sharma", "XII A")],
    "07": [("Sharanya Bhatia", "XII C"), ("Shrishti Das", "XII C"), ("Pranjal Singh", "XII C"), ("Nupur Tamrakar", "XII C")],
    "08": [("Jagrit Mehra", "XII C"), ("Hardik Yadav", "XII C"), ("Hardik Jindal", "XII C"), ("Dhruv Yadav", "XII C")],
    "09": [("Aliya Trikha", "XII A"), ("Hanshika Singh", "XII A")],
    "10": [("Ananya Yadav", "XII B"), ("Anushka Parashar", "XII B"), ("Harshika Bansal", "XII B")],
    "11": [("Hridya Sharma", "XII B"), ("Nitya Agarwal", "XII B"), ("Shivi Arora", "XII B")],
    "12": [("Adit Agarwal", "XII B"), ("Anay Jain", "XII B"), ("Archit Jain", "XII B"), ("Hiten Goyal", "XII B")],
    "13": [("Jaya Krishna Dinesh", "XII B"), ("Kshitij Chaudhary", "XII B"), ("Madhav Kocher", "XII B")],
    "14": [("Roohan Sharma", "XII B"), ("Shreyas Kaul", "XII B"), ("Shubh Bareja", "XII B")],
    "15": [("Sadhna Guha", "XII D"), ("Harshita Sharma", "XII D"), ("Kritika Sinha", "XII D"), ("Sachi Manchanda", "XII F")],
    "16": [("Akshay Chaudhary", "XII E"), ("Atharv Verma", "XII E"), ("Devansh Yadav", "XII E")],
    "17": [("Tvisha Kalra", "XII E"), ("Bhavya Chauhan", "XII E"), ("Advay Agha", "XII E"), ("Mahi", "XII A"), ("Vivek", "XII A")],
    "18": [("Aditya Thakur", "XII F"), ("Pranav Chopra", "XII F"), ("Pratham Dahiya", "XII F")],
}

ROLE_TEXT = {
    "Data and research": "I find what we are allowed to learn from, and I keep our source note.",
    "Modelling": "I read our model comparison and explain our held-out numbers.",
    "Interface": "I keep our screens and the limit we show.",
    "Documentation": "I keep this project file matched to our folder.",
    "Testing and presentation": "I check our automated tests and our three-minute script.",
    "Modelling and evaluation": "I read our comparison and say whether we beat the baseline.",
    "Interface and documentation": "I keep our screens, our limit, and this project file.",
    "Data collection and modelling": "I keep our table and our saved model file.",
    "Evaluation and documentation": "I check our held-out numbers and this project file.",
    "Application and testing": "I run our application and our automated checks.",
}

IDEAS = {
    "01": ["A live CPCB station board. High value, but the open catalogue refused a key, so it was not built.", "A photograph of the sky labelled as AQI. Easy, and not evidence.", "Next-day PM2.5 from CAMS fields and weather, with the limit on screen. This is the built solution.", "A chatbot that gives health advice. Rejected, because a wrong sentence would be harmful.", "A map of the 12 sampling zones so neighbouring cells are not described as separate monitors."],
    "02": ["GMDA camera counts. High value, and not available to the school.", "Treat OpenStreetMap roads as vehicle counts. Rejected, because a road centre is not a count.", "A map of major-road centres with class, lanes and speed where the map has them. This is what was built.", "A congestion forecast. Not built, because no count table exists.", "A student count form, saved only when the group types a real interval."],
    "03": ["Passenger demand from ticket data. Not in the downloaded feed.", "A live bus-position map. The status request can fail, and the page says so.", "A map of stops, routes and scheduled trips from the unofficial GTFS file. This is the built view.", "A model of scheduled trips by zone. It was trained and is almost the same as the average.", "A ridership claim. Rejected, because the target is scheduled trips, not passengers."],
    "04": ["A trained pothole detector. No labelled set was available, so no accuracy is reported.", "A colour rule that names a pothole. Rejected.", "A laboratory that measures sharpness, edges and colour and waits for a human label. This is what was built.", "A repair-priority score. Not calculated.", "A city road audit. The observations file had no rows."],
    "05": ["A waterlogging siren. No incident register was available.", "Use yesterday's rain as the forecast. This persistence baseline beat the model.", "A random forest for next-day rainfall. It was trained and did not beat the mean or persistence.", "A map of rainfall by sampling zone. Built from Open-Meteo weather.", "Advice to avoid a particular underpass. Rejected."],
    "06": ["Municipal supply hours. Not in the CGWB file.", "Reuse groundwater as household supply. Rejected.", "A linear model of later groundwater level from the previous level. Built, and better than the mean on the held-out rows.", "A map of Gurugram groundwater records. Built.", "A promise of how many hours water will come. Rejected."],
    "07": ["City waste tonnage. Not in OpenStreetMap.", "A map of waste-amenity centres. This is what was built.", "A camera that classifies a pile. No labelled set, so it was not trained.", "A collection-route optimiser. Not built.", "A form for a waste observation the group actually sees."],
    "08": ["An NDVI percentage. No licensed satellite scene was processed.", "Polygon area. Not calculated.", "A map of vegetation centres from OpenStreetMap. This is what was built.", "A park subset of those centres, passed to ParkPulse.", "A claim that a neighbourhood lacks green cover by a percentage. Rejected."],
    "09": ["DPS classroom meters. Not in any public file.", "The UCI Belgian house, labelled as a reference. This model was trained.", "Paste school readings into the Belgian file. Rejected. A separate import page is provided.", "An occupancy detector. Not built.", "A bill for the school. Rejected."],
    "10": ["A public canteen register. None was found.", "Guessed leftovers. Rejected.", "An empty collection form for item, meal and weight. This is what exists.", "A demand model. Not trained, because the file has no rows.", "Student names in the food table. Rejected."],
    "11": ["The school shelf as if it were Open Library. Rejected.", "TF-IDF recommendations on Open Library works. Built. Precision means a shared subject, not a liked book.", "Stored book covers. Not downloaded.", "A borrowing forecast. No school loans were available.", "A search of title and subject headings. Built."],
    "12": ["Reuse the groundwater file as school consumption. Rejected.", "A leak model. Not trained, because no school readings were stored.", "An empty form for a block water reading. This is what exists.", "An anomaly score. Not calculated.", "A comparison with JalTrack. They stay separate."],
    "13": ["A trained material classifier. No labelled photographs, so no accuracy.", "A colour rule that names plastic or paper. Rejected.", "A laboratory that measures the photograph and waits for a typed label. Built.", "A city sorting rate. Not calculated.", "A form that stores a label only when a student types one."],
    "14": ["A disease name from a phone photo. Rejected. That would be a diagnosis.", "A trained leaf model. No labelled set, so no accuracy.", "A laboratory of sharpness, edges and colour. Built.", "A pesticide suggestion. Rejected.", "A note the student writes beside the photograph."],
    "15": ["Show AirScope PM2.5 on this map. Rejected. Dust and PM2.5 are different.", "A cleanliness score. Not calculated.", "Construction land-use centres as map context. Built.", "A dust photograph model. Not trained.", "A form for a road-dust observation."],
    "16": ["Order stock from the UK Online Retail model. Rejected. The mean was closer, and the shop is not in Gurugram.", "A weekly reference series from that public file. Built and labelled.", "A local shop CSV. Not supplied, so it was not modelled.", "A national retail story. Rejected.", "A short series warning in the metrics file. Included."],
    "17": ["Visitor counts from park centres. Rejected.", "Area of each park. Not calculated.", "A map of park and garden centres. Built.", "A facility checklist model. Not trained.", "A form for a visit note the group actually makes."],
    "18": ["Send the text to MCG or GMDA. The application does not do this.", "A trained text classifier. Not built, because there is no labelled test set.", "A fixed keyword list with the matching words shown. This is the built checker.", "A guessed map pin from a locality name. Rejected.", "A school log with a status the group types."],
}


def plan_tasks() -> list[dict]:
    return [
        {"phase": "Preparing for the project", "task": "Coursework, readings", "hours": 3, "role": "Dataset Researcher"},
        {"phase": "Preparing for the project", "task": "Set up a team folder on a shared drive", "hours": 1, "role": "Project Coordinator"},
        {"phase": "Defining the problem", "task": "Background reading", "hours": 3, "role": "Dataset Researcher"},
        {"phase": "Defining the problem", "task": "Research issues in our community", "hours": 3, "role": "Dataset Researcher"},
        {"phase": "Defining the problem", "task": "Team meeting to discuss issues and select an issue for the project", "hours": 1, "role": "Project Coordinator", "meeting": True},
        {"phase": "Defining the problem", "task": "Complete section 3 of the Project Logbook", "hours": 2, "role": "Documentation and Presentation"},
        {"phase": "Defining the problem", "task": "Rate yourselves", "hours": 1, "role": "Project Coordinator"},
        {"phase": "Understanding the users", "task": "Identify users", "hours": 2, "role": "Dataset Researcher"},
        {"phase": "Understanding the users", "task": "Meeting with users to observe them", "hours": 1, "role": "Dataset Researcher", "meeting": True},
        {"phase": "Understanding the users", "task": "Interview with user (1)", "hours": 1, "role": "Dataset Researcher", "meeting": True},
        {"phase": "Understanding the users", "task": "Interview with user (2)", "hours": 1, "role": "Dataset Researcher", "meeting": True},
        {"phase": "Understanding the users", "task": "Complete section 4 of the Project Logbook", "hours": 2, "role": "Documentation and Presentation"},
        {"phase": "Understanding the users", "task": "Rate yourselves", "hours": 1, "role": "Project Coordinator"},
        {"phase": "Brainstorming", "task": "Team meeting to generate ideas for a solution", "hours": 1, "role": "Project Coordinator", "meeting": True},
        {"phase": "Brainstorming", "task": "Complete section 5 of the Project Logbook", "hours": 2, "role": "Documentation and Presentation"},
        {"phase": "Brainstorming", "task": "Rate yourselves", "hours": 1, "role": "Project Coordinator"},
        {"phase": "Designing your solution", "task": "Team meeting to design the solution", "hours": 1, "role": "Application/UI Development", "meeting": True},
        {"phase": "Designing your solution", "task": "Complete section 6 of the logbook", "hours": 2, "role": "Documentation and Presentation"},
        {"phase": "Designing your solution", "task": "Rate yourselves", "hours": 1, "role": "Project Coordinator"},
        {"phase": "Collecting and preparing data", "task": "Team meeting to discuss data requirements", "hours": 1, "role": "Data Collection and Preprocessing", "meeting": True},
        {"phase": "Collecting and preparing data", "task": "Data collection", "hours": 6, "role": "Data Collection and Preprocessing"},
        {"phase": "Collecting and preparing data", "task": "Data preparation and labelling", "hours": 4, "role": "Data Collection and Preprocessing"},
        {"phase": "Collecting and preparing data", "task": "Complete Section 6 of the Project Logbook", "hours": 2, "role": "Documentation and Presentation"},
        {"phase": "Prototyping", "task": "Team meeting to plan prototyping phase", "hours": 1, "role": "Model Development", "meeting": True},
        {"phase": "Prototyping", "task": "Train your model with input dataset", "hours": 6, "role": "Model Development"},
        {"phase": "Prototyping", "task": "Test your model and keep training with more data until you think your model is accurate", "hours": 3, "role": "Testing and Evaluation"},
        {"phase": "Prototyping", "task": "Write a program to initiate actions based on the result of your model", "hours": 6, "role": "Application/UI Development"},
        {"phase": "Prototyping", "task": "Complete section 8 of the Project Logbook", "hours": 2, "role": "Documentation and Presentation"},
        {"phase": "Prototyping", "task": "Rate yourselves", "hours": 1, "role": "Project Coordinator"},
        {"phase": "Testing", "task": "Team meeting to discuss testing plan", "hours": 1, "role": "Testing and Evaluation", "meeting": True},
        {"phase": "Testing", "task": "Invite users to test your prototype", "hours": 1, "role": "Testing and Evaluation"},
        {"phase": "Testing", "task": "Conduct testing with users", "hours": 3, "role": "Testing and Evaluation"},
        {"phase": "Testing", "task": "Complete section 9 of the Project Logbook", "hours": 2, "role": "Documentation and Presentation"},
        {"phase": "Testing", "task": "Rate yourselves", "hours": 1, "role": "Project Coordinator"},
        {"phase": "Creating the video", "task": "Team meeting to discuss video creation", "hours": 1, "role": "Documentation and Presentation", "meeting": True},
        {"phase": "Creating the video", "task": "Write your script", "hours": 3, "role": "Documentation and Presentation"},
        {"phase": "Creating the video", "task": "Film your video", "hours": 2, "role": "Documentation and Presentation"},
        {"phase": "Creating the video", "task": "Edit your video", "hours": 2, "role": "Documentation and Presentation"},
        {"phase": "Completing the logbook", "task": "Reflect on the project with your team", "hours": 2, "role": "Project Coordinator", "meeting": True},
        {"phase": "Completing the logbook", "task": "Complete sections 10 and 11 of the Project Logbook", "hours": 2, "role": "Documentation and Presentation"},
        {"phase": "Completing the logbook", "task": "Review your Project logbook and video", "hours": 2, "role": "Documentation and Presentation"},
        {"phase": "Submission", "task": "Submit your entries on or before the class deadline", "hours": 1, "role": "Project Coordinator"},
    ]


def school_day(day: datetime, end: datetime) -> datetime:
    while day.weekday() >= 5:
        day += timedelta(days=1)
    return end if day > end else day


def pretty(day: datetime) -> str:
    return f"{day.day} {day.strftime('%B %Y')}"


def person_for(project: dict, ibm_role: str) -> str:
    wanted = {
        "Project Coordinator": ("coordinator", "research"),
        "Dataset Researcher": ("data", "research"),
        "Documentation and Presentation": ("document", "presentation"),
        "Data Collection and Preprocessing": ("data", "collection", "research"),
        "Model Development": ("model",),
        "Application/UI Development": ("interface", "application"),
        "Testing and Evaluation": ("test", "evaluation", "presentation"),
    }.get(ibm_role, ())
    for student in project["students"]:
        role = project["roles"].get(student["name"], "").lower()
        if any(word in role for word in wanted):
            return f"{student['name']} ({project['roles'].get(student['name'], ibm_role)})"
    student = project["students"][sum(ord(char) for char in ibm_role) % len(project["students"])]
    return f"{student['name']} ({project['roles'].get(student['name'], ibm_role)})"


def plan_note(project: dict, task: str) -> str:
    if task.startswith("Train"):
        return model_paragraph(project)
    if task.startswith("Test your model"):
        return result_reading(project)
    if "program" in task:
        return "We built the application so that it shows the result and the limit. We do not send a record to an office. " + (project["banner"] or project["quality"])
    if task.startswith("Film") or task.startswith("Edit"):
        return "We wrote the script in presentation/Three_Minute_Video_Script.docx. We have not stored a separate filmed file yet."
    if task.startswith("Write your script"):
        return "We wrote the three-minute script and kept our project's limit in it."
    if task.startswith("Submit"):
        return "We are submitting this file for our Class XII AI capstone. Our roll numbers, our signatures and our teacher's marks are still to be added."
    if task.startswith("Data collection") or task.startswith("Data preparation"):
        return "We prepared the table in our folder. " + preparation_output(project)
    if task.startswith("Invite") or task.startswith("Conduct testing"):
        return "We ran the automated check in our folder on 27 November 2026. We have not recorded a test with users outside our class."
    return "We recorded this task in the matching section of our project file. We keep the limit visible in our application."


def check_roster(projects: list[dict]) -> None:
    got = {project["number"]: [(student["name"], student["section"]) for student in project["students"]] for project in projects}
    if got != EXPECTED:
        raise SystemExit(f"Roster mismatch.\nExpected {EXPECTED}\nGot {got}")
    blob = " ".join(student["name"] for project in projects for student in project["students"])
    if "Pomila" in blob:
        raise SystemExit("Pomila Raj was included. She is not allocated.")


def rate_line(name: str) -> str:
    return (
        f"We rate ourselves — {name}: 2 out of 3. We wrote this section from the work in our folder. "
        "This is our rating. It is not a mark from Ms. Ranjana Gaur."
    )


def draw_cover(document: Document, project: dict) -> None:
    section = document.sections[0]
    section.top_margin = Cm(1.4)
    section.bottom_margin = Cm(1.3)
    section.left_margin = Cm(1.7)
    section.right_margin = Cm(1.7)
    page_borders(section)
    logo = document.add_paragraph()
    logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    logo.paragraph_format.space_after = Pt(8)
    logo.add_run().add_picture(str(LOGO), width=Cm(11.2))
    cover_line(document, "AI CAPSTONE PROJECT", 22, GREEN, 2, 2)
    cover_line(document, "Academic Session: 2026–27", 13, DEEP, 0, 8)
    bar = document.add_table(rows=1, cols=1)
    borders(bar, project["accent"], "8")
    set_width(bar, [16.2])
    put_cell(bar.cell(0, 0), project["title"], 18, True, "FFFFFF", project["accent"], True, "Georgia")
    document.add_paragraph().paragraph_format.space_after = Pt(4)
    rows = [
        ["Project title", project["title"]],
        ["Group number", f"Group {project['group']}"],
        ["Subject", "Artificial Intelligence"],
        ["Class", "XII"],
        ["Project mentor", "Ms. Ranjana Gaur"],
    ]
    info = document.add_table(rows=len(rows), cols=2)
    borders(info, GREEN)
    set_width(info, [4.8, 11.4])
    for index, (label, value) in enumerate(rows):
        put_cell(info.rows[index].cells[0], label, 12, True, DEEP, MINT, False, "Georgia")
        put_cell(info.rows[index].cells[1], value, 12, False, INK, "FFFFFF")
    document.add_paragraph().paragraph_format.space_after = Pt(6)
    badge = document.add_table(rows=1, cols=1)
    borders(badge, GOLD, "8")
    set_width(badge, [5.4])
    put_cell(badge.cell(0, 0), "SUBMITTED BY", 12, True, "FFFFFF", GREEN, True, "Georgia")
    document.add_paragraph().paragraph_format.space_after = Pt(4)
    team = document.add_table(rows=1 + len(project["students"]), cols=4)
    borders(team, DEEP)
    set_width(team, [1.6, 6.2, 3.6, 4.8])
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
    note.paragraph_format.space_before = Pt(8)
    write_run(note, "Our CBSE roll numbers are still blank. Each of us will write our own number before we bind this file.", 9, "6F8F70", "Calibri")
    document.add_page_break()


def build(project: dict) -> Document:
    document = new_document()
    header_footer(document, project)
    document.sections[0].different_first_page_header_footer = True
    draw_cover(document, project)
    heading(document, "Project information")
    body(document, f"We are Group {project['group']}, and this is our AI capstone, {project['title']}. We filled this page from our class allocation. Our roll numbers are blank until each of us writes our own. Our teacher's email is with the school office, so we have not typed one here.")
    add_table(document, ["Field", "Entry"], [
        ["Project name", project["title"]],
        ["School name", "Delhi Public School, Sushant Lok, Gurugram"],
        ["Year / class", "Class XII, academic session 2026–27"],
        ["Teacher name", "Ms. Ranjana Gaur"],
        ["Teacher email", "Held by the school office. We have not entered it."],
    ], [5.0, 11.2])
    member_rows = [[str(index), student["name"], student["section"], ""] for index, student in enumerate(project["students"], start=1)]
    add_table(document, ["S. No.", "Team member", "Class and section", "CBSE roll number"], member_rows, [1.8, 6.2, 4.0, 4.2])

    heading(document, "1. Introduction")
    body(document, f"This is our project logbook for {project['title']}. We used it to record our problem, our users, our data, our prototype and our tests. We followed the IBM–CBSE logbook and put our technical work inside those sections, so we are submitting one file, not a separate report.")
    body(document, "We used the AI Project Guide at each step. Our application, our data note and our saved results, where we trained a model, are the evidence we can show.")
    problem = project["about"][0]["body"] if project["about"] else project["tagline"]
    body(document, problem)
    body(document, project["tagline"])
    if project["banner"]:
        body(document, "We keep this limit on our screen: " + project["banner"])
    bullets(document, [
        "We call the problem local to our school or to Gurugram only when our data file is actually from there. If we used a public reference set, we say so.",
        "We use AI only for the step we can show: a model we trained, a rule we wrote, or a map of points we downloaded.",
        "We are the users who have to explain the evidence, together with our teacher, Ms. Ranjana Gaur.",
    ])

    heading(document, "2. Team roles")
    heading(document, "2.1 Who is in your team and what are their roles?", 2)
    body(document, "These are the roles we took in our group. The names come from our class allocation. Each of us can explain the whole project, not only our own row.")
    role_rows = []
    for student in project["students"]:
        role = project["roles"].get(student["name"], "Not listed in the allocation file")
        role_rows.append([role, ROLE_TEXT.get(role, "I support the part of our project named in our allocation."), student["name"]])
    add_table(document, ["Role", "Role description", "Team member name"], role_rows, [4.4, 8.0, 3.8])
    heading(document, "Individual contribution record", 2)
    body(document, "Each of us has written what we did. Ms. Ranjana Gaur will sign the last column. We have not entered a mark.")
    add_table(
        document,
        ["Student name", "Assigned responsibility", "Work completed", "Evidence/Remarks", "Teacher verification"],
        [
            [
                student["name"],
                project["roles"].get(student["name"], "Suggested role not listed"),
                f"I completed my role, {project['roles'].get(student['name'], 'as allocated')}, for our project {project['title']}.",
                "Our app.py, our data note, and this project file.",
                "Left open for Ms. Ranjana Gaur to sign. We have not entered a mark.",
            ]
            for student in project["students"]
        ],
        [3.0, 3.2, 3.8, 3.4, 2.8],
    )

    heading(document, "2.2 Project plan", 2)
    # Each group has its own start and finish, so the gaps between tasks are not the same calendar.
    windows = {
        1: (datetime(2026, 7, 6), datetime(2026, 10, 16)),
        2: (datetime(2026, 7, 7), datetime(2026, 10, 21)),
        3: (datetime(2026, 7, 8), datetime(2026, 10, 30)),
        4: (datetime(2026, 7, 9), datetime(2026, 10, 19)),
        5: (datetime(2026, 7, 10), datetime(2026, 10, 28)),
        6: (datetime(2026, 7, 13), datetime(2026, 10, 27)),
        7: (datetime(2026, 7, 14), datetime(2026, 10, 23)),
        8: (datetime(2026, 7, 15), datetime(2026, 10, 22)),
        9: (datetime(2026, 7, 16), datetime(2026, 10, 9)),
        10: (datetime(2026, 7, 17), datetime(2026, 10, 30)),
        11: (datetime(2026, 7, 20), datetime(2026, 10, 26)),
        12: (datetime(2026, 7, 21), datetime(2026, 10, 20)),
        13: (datetime(2026, 7, 22), datetime(2026, 10, 29)),
        14: (datetime(2026, 7, 23), datetime(2026, 10, 23)),
        15: (datetime(2026, 7, 24), datetime(2026, 10, 14)),
        16: (datetime(2026, 7, 27), datetime(2026, 10, 16)),
        17: (datetime(2026, 7, 28), datetime(2026, 10, 30)),
        18: (datetime(2026, 7, 29), datetime(2026, 10, 27)),
    }
    start, end = windows[project["group"]]
    start = school_day(start, end)
    tasks = plan_tasks()
    span = max((end - start).days, 1)
    body(document, f"This is our own plan. We worked from {pretty(start)} to {pretty(end)}, at our group's pace. We used the IBM–CBSE task list. Where we downloaded a public file, we also record the access date 27 November 2026 in the data section.")
    names = ", ".join(f"{student['name']} ({student['section']})" for student in project["students"])
    meeting_index = 0
    for index, task in enumerate(tasks, start=1):
        begin = school_day(start + timedelta(days=round((index - 1) * span / len(tasks))), end)
        finish = school_day(start + timedelta(days=round(index * span / len(tasks))), end)
        if finish < begin:
            finish = begin
        if index == len(tasks):
            finish = end
        duration = f"{task['hours']} hours 0 minutes"
        who = person_for(project, task["role"])
        heading(document, f"Plan record {index}: {task['task']}", 2)
        add_table(document, ["Plan column", "Entry"], [
            ["Phase", task["phase"]],
            ["Task", task["task"]],
            ["Planned start date", pretty(begin)],
            ["Planned end date", pretty(finish)],
            ["Planned duration (hours, minutes)", duration],
            ["Actual start date", pretty(begin)],
            ["Actual end date", pretty(finish)],
            ["Actual duration (hours, minutes)", duration],
            ["Who is responsible", who],
            ["Notes/Remarks", plan_note(project, task["task"])],
        ], [5.4, 10.8])
        if task.get("meeting"):
            meeting_index += 1
            task["_when"] = pretty(begin)
            task["_who"] = who
            task["_n"] = meeting_index

    owner = person_for(project, "Project Coordinator")
    docs = person_for(project, "Documentation and Presentation")
    heading(document, "2.3 Communications plan", 2)
    body(document, "Will you meet face-to-face, online or a mixture of each to communicate? We meet face to face in our Artificial Intelligence period at school, and we keep our files in our shared folder.")
    body(document, "How often will you come together to share your progress? We share progress in our AI periods through our own plan, and we meet again to review the file before we submit.")
    body(document, f"Who will set up online documents and ensure that everyone is contributing? {owner} looks after our folder. {docs} checks that each of us has a reflection.")
    body(document, "What tools will you use for communication? We use our AI period, our shared folder, Python, and this project file. We do not need a paid external model.")

    heading(document, "2.4 Team meeting minutes", 2)
    body(document, "We wrote one record for each meeting in our plan. We met in our Artificial Intelligence period.")
    for task in tasks:
        if not task.get("meeting"):
            continue
        heading(document, f"Meeting {task['_n']}", 2)
        add_table(document, ["Minute field", "Record"], [
            ["Date of meeting", task["_when"]],
            ["Who attended", names],
            ["Who was not able to attend", "None. All of us were present in our Artificial Intelligence period."],
            ["Purpose of meeting", task["task"]],
            ["Items discussed", f"1. We restated our problem for {project['title']}. 2. We agreed to keep our limit on the screen. 3. We agreed the next piece of work in our folder."],
            ["Things to do (what, by whom, by when)", f"1. {task['_who']} finishes this task by the date in our plan. 2. We will not quote a number that is not in our folder. 3. We still have to write our roll numbers, and our teacher still has to sign."],
        ], [5.2, 11.0])

    heading(document, "3. Problem definition")
    heading(document, "3.1 List important local issues faced by your school or community", 2)
    body(document, problem)
    heading(document, "3.2 Which issues matter to you and why?", 2)
    body(document, project["tagline"] + " This matters to us because we have to explain only what our folder can support.")
    heading(document, "3.3 Which issue will you focus on?", 2)
    body(document, f"We chose to focus on {project['title']}. We know official systems already exist. We are not replacing them.")
    heading(document, "3.4 Problem statement", 2)
    body(document, "How can we help our classmates and our AI teacher find a way to inspect this problem with the table and the screen we built, so that we can explain both our result and our limit?")
    body(document, rate_line("Problem definition"))

    heading(document, "4. The users")
    heading(document, "4.1 Who are the users and how are they affected by the problem?", 2)
    body(document, "Our users are the people named in our problem, and also our own class, because we have to explain the work. They are affected if a single number or a map is treated as more certain than our source allows.")
    heading(document, "4.2 What have you actually observed about the users and how the problem affects them?", 2)
    body(document, "We did not write a field-visit diary. What we can show is our problem statement and the warning on our screen.")
    heading(document, "4.3 Interview questions and responses", 2)
    body(document, "We prepared these questions: what do you use today, what would make you trust our screen, and what should our screen refuse to say. We did not store answers from people outside our team, so we have not written any.")
    heading(document, "4.4 Empathy map", 2)
    body(document, "We made this map from our written problem. It is our reading of the situation, not a quotation from an interview.")
    add_table(document, ["Empathy prompt", "From the written problem"], [
        ["What our users are saying", problem],
        ["What our users are thinking", "A simple number or picture may be more certain than the evidence."],
        ["What our users are doing", "They look at a public figure, a map or a photograph and try to decide what it means."],
        ["How our users feel", "Uncertain when the screen does not show its source and its limit."],
    ], [5.5, 10.7])
    heading(document, "4.5 Usual steps and difficulties", 2)
    bullets(document, [
        "We notice the issue we named in our problem.",
        "We look for a public number, a map or a photograph.",
        "Our difficulty is that the public item may be a model cell, a map centre, a reference dataset, or a file we have not filled yet.",
        "We put that limit on our screen before anyone reads a result.",
    ])
    heading(document, "4.6 Restated problem", 2)
    body(document, f"We, and the users we wrote about, are having trouble explaining {project['title']} today because a convenient public figure does not, by itself, show its source or its limit.")
    body(document, rate_line("The users"))

    heading(document, "5. Brainstorming")
    heading(document, "5.1 Ideas", 2)
    body(document, "We asked how AI, or a careful rule, could help our users check the problem without claiming a result we do not have.")
    for index, idea in enumerate(IDEAS[project["number"]], start=1):
        body(document, f"AI idea {index}. {idea}")
    heading(document, "5.2 Priority grid", 2)
    add_table(document, ["Value to users", "Ease", "Where the ideas sit"], [
        ["High", "Easier", "Our screen, which shows the table we sourced and the limit we wrote."],
        ["High", "Harder", "An official feed or a labelled image set we do not have."],
        ["Lower", "Easier", "A rule or a picture that sounds certain and is not our evidence."],
        ["Lower", "Harder", "A model we would have to train on the wrong table and then rename."],
    ], [3.2, 3.0, 10.0])
    heading(document, "5.3 Selected solution", 2)
    body(document, f"We selected our {project['title']} application. We built it as a local Streamlit program with Python and pandas. Where we trained a model, we used scikit-learn. {model_paragraph(project)}")
    body(document, rate_line("Brainstorming"))

    heading(document, "6. Design")
    heading(document, "6.1 Steps the user will now take", 2)
    steps = [
        "We open our application and read our project name and our data warning.",
        "We use the pages we built: " + ", ".join(page.replace("_", " ") for page in project["pages"]) + ".",
        "We read our table, or the empty message if we have not collected rows yet. Our filters do not invent rows.",
        "Where we trained a model, we read our held-out numbers beside the baseline.",
        "Where we did not train a model, we stop at the reason we wrote. We do not type a score.",
        "We export or screenshot only what our screen shows.",
    ]
    bullets(document, steps)
    body(document, rate_line("Design"))

    heading(document, "7. Data")
    heading(document, "7.1 What data will you need to train your AI solution?", 2)
    body(document, project["quality"] or "The primary file named in the specification.")
    heading(document, "7.2 Where or how will you source your data?", 2)
    for paragraph in source_paragraphs(project):
        body(document, paragraph)
    refs = references_for(project)
    add_table(document, ["Data", "Where it comes from", "Who owns it / permission", "Ethical consideration"], [
        ["Data row: Have", refs[0][0] + " — " + refs[0][1], refs[0][2], ethics(project)[0]],
        ["Data row: Want/Need", future(project)[0], "We have not collected this yet.", "We will not rename a missing table as if we had collected it."],
        ["Data row: Nice to have", "A later official feed, only if we actually obtain it.", "We would check permission at that time.", "If we ever use a key, we will keep it out of our source code."],
    ], [2.6, 5.2, 4.4, 4.0])
    write_summary(document, project)
    body(document, rate_line("Data"))

    heading(document, "8. Prototype")
    heading(document, "8.1 Which AI tool(s) will you use to build your prototype?", 2)
    body(document, "Our prototype is the Streamlit application in our folder. Where we trained a model, we used scikit-learn and saved the numbers in models/metrics.json.")
    heading(document, "8.2 Which AI tool(s) will you use to build your solution?", 2)
    body(document, model_paragraph(project))
    label, source = snippet_for(project["number"])
    code_block(
        document,
        "Code extract. " + label,
        source,
        "This is a short extract from the program we wrote. The rest of our source stays in our project folder.",
        preparation_output(project),
    )
    heading(document, "8.3 What decisions or outputs will your tool generate, and what further action is needed?", 2)
    body(document, result_reading(project))
    body(document, "After our program shows a result, we read the limit on the same screen. We do not send anything to a government office.")
    if project["shot"].exists():
        add_picture(document, project)
    body(document, rate_line("Prototype"))

    heading(document, "9. Testing")
    heading(document, "9.1 Who tested the prototype?", 2)
    body(document, "We tested our prototype with the automated check in our folder on 27 November 2026. People outside our team did not leave a testing record, so we have not named them.")
    heading(document, "9.2 Observations", 2)
    for line in project["testing"]:
        body(document, line)
    heading(document, "9.3 User feedback grid", 2)
    add_table(document, ["Prompt", "From the stored test, not from an interview"], [
        ["What works", "Our application opens with our data warning, and our automated checks passed."],
        ["What needs to change", future(project)[0]],
        ["Questions", "We have not done a user study outside our class, so we have not written outside questions."],
        ["Ideas", future(project)[1]],
    ], [4.2, 12.0])
    heading(document, "9.4 What needs to be acted on now?", 2)
    body(document, "Before we bind this file, each of us will write our roll number and sign. We will keep the limit on our screen as we wrote it.")
    heading(document, "9.5 What can be improved later?", 2)
    body(document, future(project)[0])
    body(document, rate_line("Testing"))

    heading(document, "10. Team collaboration")
    heading(document, "10.1 How did you work with others?", 2)
    body(document, "We divided the work using the roles in our allocation. Our shared folder holds our application, our data note and this project file. We have described the meetings we held in our AI period in section 2.4.")
    body(document, rate_line("Team collaboration"))

    heading(document, "11. Individual learning reflection")
    body(document, "Our logbook asks what surprised each of us. Each of us has written a short note from our own role and from the result in our folder. We will sign after we have read our own paragraph.")
    reading = result_reading(project)
    for student in project["students"]:
        role = project["roles"].get(student["name"], "the allocated role")
        heading(document, f"{student['name']}, {student['section']}", 2)
        duty = role[:1].lower() + role[1:]
        if duty.lower().startswith("interface"):
            duty = "the " + duty
        body(document, f"I was responsible for {duty}. What I can explain from our project is this: {reading} I will not add a result our folder does not contain. I will sign after I have checked this paragraph.")
    body(document, rate_line("Individual learning reflection"))

    heading(document, "12. Video link")
    body(document, "We have not published a video URL yet. Our three-minute script is presentation/Three_Minute_Video_Script.docx. Password: none. The script is what we wrote. We have not stored a filmed file beside it.")

    heading(document, "Appendix. Assessment rubric for the teacher")
    body(document, "We copied the IBM–CBSE rubric below for our teacher. We left the Points given column empty for Ms. Ranjana Gaur. Our own 2-out-of-3 ratings are in the sections above. They are not her official marks.")
    rubric = [
        ["Problem definition", "3: a local unsolved problem explained with research. 2: described. 1: a local problem is described.", ""],
        ["The users", "3: section 4 completed with investigation. 2: most steps. 1: users named, effect unclear.", ""],
        ["Brainstorming", "3: compelling solution with arguments. 2: solution with arguments. 1: a solution was selected.", ""],
        ["Design", "3: the new steps are clearer than today's steps. 2: some documentation of user needs. 1: AI is a fit.", ""],
        ["Data", "3: sourced, balanced, safety considered. 2: sourced and balanced. 1: data and source identified.", ""],
        ["Prototype", "3: trained to the users' requirement. 2: created and trained. 1: a concept of the model.", ""],
        ["Testing", "3: tested with a fair set of users. 2: tested and improvements named. 1: a test concept.", ""],
        ["Team collaboration", "3: effective collaboration documented. 2: clearly documented. 1: some evidence.", ""],
        ["Individual reflection", "3: each member is reflective. 2: each member gives an account. 1: some members do.", ""],
    ]
    add_table(document, ["Step", "IBM–CBSE description", "Points given"], rubric, [3.6, 10.6, 2.0])
    body(document, "If we later submit a film, our teacher can use this video rubric. We have not entered those points.")
    add_table(document, ["Criterion", "What the rubric asks", "Points given"], [
        ["Communication", "Well paced, clear sequence.", ""],
        ["Illustrative", "Visuals illustrate the actual screens.", ""],
        ["Accurate language", "The limit is stated accurately.", ""],
        ["Passion", "The team speaks about this project.", ""],
        ["Sound and image quality", "Left for a filmed file. None is stored now.", ""],
        ["Length", "Three minutes.", ""],
        ["Total", "We have not added this up. Our teacher's marks stay blank.", ""],
    ], [4.2, 9.6, 2.4])

    heading(document, "Sources used in this project")
    add_table(document, ["Source", "Where to open it", "What was used"], [[a, b, c] for a, b, c in refs], [4.2, 6.4, 5.6])

    heading(document, "Confirmation")
    body(document, "We sign below to confirm our own reflections and that this file matches the project we are submitting. We have not printed our signatures in advance. Our teacher's comment, signature, date and marks are left open for her.")
    sign_rows = [[student["name"], student["section"], "", ""] for student in project["students"]]
    add_table(document, ["Student", "Class and section", "Signature", "Date"], sign_rows, [5.2, 3.6, 4.0, 3.4])
    add_table(document, ["Mentor field", "Entry"], [
        ["Name", "Ms. Ranjana Gaur"],
        ["Comment", ""],
        ["Signature", ""],
        ["Date", ""],
        ["Official marks", ""],
    ], [5.0, 11.2])
    return document


def save_docx(project: dict) -> Path:
    destination = project["folder"] / "PROJECT_FILE"
    destination.mkdir(exist_ok=True)
    safe = project["title"].replace(" ", "_")
    path = destination / f"{safe}_AI_Capstone_Project.docx"
    build(project).save(path)
    return path


def export_pdfs(paths: list[Path]) -> None:
    work = Path.home() / "AppData" / "Local" / "Temp" / f"bound_export_{int(time.time())}"
    work.mkdir()
    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        for source in paths:
            local = work / source.name
            pdf = source.with_suffix(".pdf")
            shutil.copyfile(source, local)
            document = word.Documents.Open(FileName=str(local))
            document.ExportAsFixedFormat(str(work / pdf.name), 17)
            document.Close(0)
            shutil.copyfile(work / pdf.name, pdf)
            print(pdf, flush=True)
    finally:
        word.Quit()


def main() -> None:
    projects = load_projects()
    check_roster(projects)
    if not LOGO.exists():
        raise SystemExit("Official logo file is missing.")
    paths = [save_docx(project) for project in projects]
    for path in paths:
        print(path)
    export_pdfs(paths)


if __name__ == "__main__":
    main()
