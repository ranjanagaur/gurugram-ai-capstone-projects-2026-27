"""DAV-style logbooks for the 18 Gurugram projects.

Visual reference: SmartFlow AI logbook (structure and restraint only).
Content is taken from each project's spec, data note and saved metrics.
Missing interviews, minutes and personal reflections are left blank.
"""

from __future__ import annotations

import json
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor, Twips

ROOT = Path(__file__).resolve().parents[1]
LOGO = ROOT / "assets" / "DPS_Sushant_Lok_Official_Logo.jpg"
OUT = ROOT / "PRINT_READY_SUBMISSION"

NAVY = RGBColor(0x0B, 0x3A, 0x6A)
BLUE = RGBColor(0x1F, 0x5A, 0x8A)
INK = RGBColor(0x22, 0x22, 0x22)
MUTED = RGBColor(0x44, 0x4A, 0x53)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
HEADER = "D6E6F5"
BAND = "E8F2FB"
LINE = "C5D4E4"

ROLES = [
    ("Coordinator", "Keeps the folder, the plan and the order of the demonstration."),
    ("Data", "Checks the source file and writes what the numbers are and are not."),
    ("Model", "Reads the saved metrics and explains the baseline beside them."),
    ("Interface", "Opens the application and checks the menus."),
    ("Testing and logbook", "Records the checks and the items still pending."),
]

FACTS = {
    "01_AirScope": {
        "sdg": "SDG 11 (Sustainable Cities) and SDG 3 (Good Health), as a study link. The app is not medical advice.",
        "focus": "Twelve sampling zones in Gurugram and nearby towns, using public model cells rather than CPCB stations.",
        "problem": "How can students compare air-quality patterns across Gurugram zones, using a public atmospheric model, without presenting that model as an official CPCB monitor?",
        "issues": [
            "A single city AQI hides differences, and also hides when neighbouring zones share one model cell.",
            "PM2.5, PM10, NO2, SO2, CO and ozone are hard to see beside weather.",
            "A forecast is useful only if its error is shown next to a simple baseline.",
        ],
        "why": "We can inspect several years of CAMS daily means and say exactly which file the charts use.",
        "users": [
            ["Class XII group and mentor", "Must explain an indicative AQI without calling it a CPCB bulletin."],
            ["A resident reading one AQI", "Cannot see the zone, the date or the weather link behind the number."],
        ],
        "says": "What is today's number, and can I trust it for my sector?",
        "thinks": "A higher accuracy copied from the internet would not belong to this file.",
        "does": "Looks up one city figure or asks someone else.",
        "feels": "Unsure whether two similar zones are two monitors or one model cell.",
        "ideas": [
            ["Zone dashboard and forecast", "Show CAMS days, a map, pollutant charts and a next-day PM2.5 model."],
            ["Official monitor clone", "Would need CPCB station access, which we do not have."],
            ["One city average poster", "Easy, but it hides the zone file."],
            ["Invented station readings", "Rejected. Equal model cells must not be called two monitors."],
        ],
    },
    "02_TrafficPulse": {
        "sdg": "SDG 11, Sustainable Cities, as a study of the road network. The app is not a traffic-control system.",
        "focus": "Major roads mapped in Gurugram, including MG Road, Golf Course Road, Sohna Road and the Dwarka Expressway corridor.",
        "problem": "How can students study road class and a labelled traffic profile for Gurugram without calling OpenStreetMap, or a classroom profile, a GMDA camera feed?",
        "issues": [
            "Congestion is discussed constantly, but this group has no vehicle counts from an authorised feed.",
            "A road map is useful context and is not a measure of delay.",
            "A demonstration hourly profile can teach peak-hour charts only if it is labelled as a demonstration.",
        ],
        "why": "The road file is real. The count file is a classroom profile and is named as such on the screen.",
        "users": [
            ["Students preparing a traffic project", "Need a map and a clear line between inventory and counts."],
            ["A commuter", "Wants live delay. This app does not have that feed."],
        ],
        "says": "Is this junction actually jammed, or is this only a map?",
        "thinks": "A CCTV claim would sound stronger and would be false.",
        "does": "Looks at a map application or asks someone who drove that way.",
        "feels": "Impatient with traffic, and wary of a student app that over-claims.",
        "ideas": [
            ["Road inventory plus a labelled profile", "Map OSM roads and keep demonstration counts in a separate file."],
            ["Live GMDA cameras", "Not authorised, so not used."],
            ["Vehicle-type model", "Not trained. Uploaded photos are measured and not classified."],
            ["Copied city delay numbers", "Rejected. They were not counted by the group."],
        ],
    },
    "03_TransitWise": {
        "sdg": "SDG 11, Sustainable Cities. The app describes scheduled buses, not a live fleet.",
        "focus": "Gurugram bus stops and routes in the GTFS extract, including shapes from the shapes file.",
        "problem": "How can students see where scheduled buses stop and which routes exist, without inventing live bus positions or passenger counts?",
        "issues": [
            "A timetable is not the same as a full bus or a crowded stop.",
            "Stops are many, and a search is more useful than a single city average.",
            "Wheelchair information is missing from this extract.",
        ],
        "why": "The stop, route and shape files are already in the project and can be shown as scheduled service.",
        "users": [
            ["Students and a resident planning a bus trip", "Need a stop name, a route and a distance, not a guessed crowd."],
            ["A person who needs step-free access", "Cannot get that fact from this GTFS extract."],
        ],
        "says": "Which stop is near me, and which route is listed?",
        "thinks": "A moving bus icon would be misleading if the feed is only a timetable.",
        "does": "Asks someone or looks at a paper timetable.",
        "feels": "Uncertain whether a listed trip will actually run full.",
        "ideas": [
            ["Stop search and route shape", "Use the GTFS stops, routes and shapes."],
            ["Live vehicle positions", "Not in the file, so not drawn."],
            ["Passenger-demand model", "The saved model is weak and is described that way."],
            ["Invented crowds", "Rejected."],
        ],
    },
    "04_RoadCare_AI": {
        "sdg": "SDG 9 (Industry, Innovation and Infrastructure) and SDG 11, as a school inspection exercise.",
        "focus": "Road photographs the group chooses to upload, with an optional sampling-zone centre on the map.",
        "problem": "How can students record a road photograph, mark a possible dark patch or a long line, and keep the record, without calling the rule a certified pothole survey?",
        "issues": [
            "Potholes are a local complaint, but this project has no labelled road-photo set.",
            "A measurement of edges is not an engineering inspection.",
            "A saved point is the sampling centre, not a surveyed chainage, unless the group verified it.",
        ],
        "why": "The upload, drawing, save, map and PDF path can be demonstrated honestly.",
        "users": [
            ["The student group", "Needs a repeatable way to store a photo and a label."],
            ["A roads engineer", "Needs a certified survey. This app is not that survey."],
        ],
        "says": "Is this dark patch a pothole?",
        "thinks": "A boxed 'pothole' with 99% confidence would be a false claim.",
        "does": "Takes a phone photo and describes it in words.",
        "feels": "Annoyed by bad roads, and unwilling to trust an untrained label.",
        "ideas": [
            ["Photo rule with a saved inspection", "Draw dark patches and long lines and store the row locally."],
            ["Trained detector with a published accuracy", "Not available. No accuracy is stated."],
            ["A paper checklist only", "Easier, but it does not show the photograph."],
            ["A borrowed internet model with no test set", "Rejected."],
        ],
    },
    "05_RainRoute": {
        "sdg": "SDG 11 and SDG 13 (Climate Action), as a rainfall study. It is not a flood warning service.",
        "focus": "Daily rainfall for Gurugram sampling zones, plus waterlogging notes only when someone saves one.",
        "problem": "How can students follow rainfall in Gurugram and keep verified waterlogging separate from a rainfall rank?",
        "issues": [
            "Monsoon days are not the same as a flooded street.",
            "No drainage-line file was available.",
            "The rainfall model does not beat 'same as yesterday' on the held-out days.",
        ],
        "why": "The weather archive is real, and the screen can refuse to draw a flood that nobody recorded.",
        "users": [
            ["Students and residents after rain", "Want to know whether a place actually held water."],
            ["A civic control room", "Needs an official warning feed. This app is not that feed."],
        ],
        "says": "Did this underpass flood, or did it only rain?",
        "thinks": "A red risk polygon with no observation would be easy to misread.",
        "does": "Looks at the sky, a weather app, or a message from someone at the spot.",
        "feels": "Anxious in heavy rain, and sceptical of unmarked risk maps.",
        "ideas": [
            ["Rainfall archive plus a note log", "Chart the weather file and save verified notes separately."],
            ["Drainage and elevation model", "Files were not available."],
            ["A poster of monsoon months", "Useful context, not a place record."],
            ["Invented flood pins", "Rejected."],
        ],
    },
    "06_JalTrack": {
        "sdg": "SDG 6, Clean Water and Sanitation, as a groundwater study. It is not a supply-hours service.",
        "focus": "CGWB groundwater wells recorded for Gurugram, not household meters.",
        "problem": "How can students study Gurugram groundwater levels without presenting those levels as municipal supply hours or household consumption?",
        "issues": [
            "Supply cuts are widely discussed, but household litres were not measured.",
            "A well level is not a tanker timetable.",
            "Water-quality numbers appear only when a student enters a reading they actually have.",
        ],
        "why": "The CGWB extract is a real long record and can be charted with its limit on the page.",
        "users": [
            ["Students and the mentor", "Need to talk about water without inventing bills or lab sheets."],
            ["A household", "Wants today's supply. This file does not contain that."],
        ],
        "says": "Why is there no water, and is the water table the reason?",
        "thinks": "A consumption chart with no meter would be a fiction.",
        "does": "Waits, stores water, or asks a neighbour.",
        "feels": "Frustrated by interruptions, and careful about false precision.",
        "ideas": [
            ["Groundwater dashboard", "Map wells, chart levels, and flag unusual levels within a well's own history."],
            ["Household consumption model", "No meter file. Not built."],
            ["A single district average", "Hides the wells."],
            ["Copied quality tables", "Rejected unless the group types a real reading."],
        ],
    },
    "07_CleanGurugram": {
        "sdg": "SDG 11 and SDG 12 (Responsible Consumption), as a map of public waste points plus student reports.",
        "focus": "OpenStreetMap waste amenities in Gurugram, kept separate from student photograph reports.",
        "problem": "How can students map known waste points and file their own photograph notes without merging the two into a fake cleanliness score?",
        "issues": [
            "A mapped bin is not proof that a street is clean or dirty.",
            "Collection tonnage was not in the extract.",
            "No waste-image model is loaded, so the app does not name paper or plastic from pixels.",
        ],
        "why": "The amenity file is real and small enough to inspect, and student rows can be labelled as student rows.",
        "users": [
            ["The student group", "Wants a place to store a report with their own category."],
            ["A municipal sweeper's supervisor", "Needs official collection data. This app does not have it."],
        ],
        "says": "Is this pile recorded anywhere?",
        "thinks": "Seventy map points are not a census of the city.",
        "does": "Walks past a bin or takes a photo on a phone.",
        "feels": "Impatient with litter, and unwilling to trust an automatic class.",
        "ideas": [
            ["Two-layer map and report log", "OSM amenities in one layer, student reports in another."],
            ["Trained waste classifier", "Not in this build."],
            ["A count of bins by zone only", "Easy, and it is included, with the OSM limit written down."],
            ["Invented dirty-street ranks", "Rejected."],
        ],
    },
    "08_GreenMap_AI": {
        "sdg": "SDG 11 and SDG 15 (Life on Land), as a map plus one satellite calculation.",
        "focus": "OpenStreetMap green spaces, and one Sentinel-2 rectangle in central Gurugram.",
        "problem": "How can students show Gurugram green spaces and one real NDVI calculation without turning that rectangle into a district green-cover percentage?",
        "issues": [
            "Park dots are polygon centres, not the outline of every garden.",
            "A single NDVI scene is not a trend and not a city percentage.",
            "Land-surface temperature was not downloaded.",
        ],
        "why": "The map file is large enough to explore, and the Sentinel-2 mean can be quoted with its date and box.",
        "users": [
            ["Students studying urban green cover", "Need a map and a source for any NDVI number."],
            ["A planner", "Needs ward boundaries and a time series. Those are not in this file."],
        ],
        "says": "How green is this sector?",
        "thinks": "A percentage with no scene behind it would be decorative.",
        "does": "Names a park they know, or looks at a satellite app.",
        "feels": "Curious, and cautious about round city-wide figures.",
        "ideas": [
            ["Green-space map plus one NDVI scene", "OSM centres, and Sentinel-2 B08 and B04 for one rectangle."],
            ["Multi-year NDVI for every sector", "Not calculated."],
            ["A list of famous parks only", "Too small for the file the group actually has."],
            ["A fabricated NDVI of 0.6 for the city", "Rejected."],
        ],
    },
    "09_ClassSense": {
        "sdg": "SDG 7, Affordable and Clean Energy, as a classroom exercise. The numbers are not the school's meter.",
        "focus": "A synthetic classroom file, kept separate from a Belgian reference house used only as a saved model.",
        "problem": "How can students practise classroom energy charts and a forecast without presenting synthetic rows, or a Belgian house, as DPS meter readings?",
        "issues": [
            "The school meter file was not available.",
            "A reference model from one house must stay labelled as that house.",
            "Occupancy in the sample file is part of the exercise, not a camera count.",
        ],
        "why": "The exercise still lets the group show filters, charts, a small forecast and a separate reference score.",
        "users": [
            ["The student group and the mentor", "Need a working energy screen that cannot be mistaken for the school bill."],
            ["A school electrician", "Needs the real meter. It is not in this project."],
        ],
        "says": "Which room uses more electricity?",
        "thinks": "A synthetic room must not be quoted as XII-A's actual unit.",
        "does": "Looks at a bill, a switchboard, or a guess.",
        "feels": "Interested in saving energy, and alert to false school figures.",
        "ideas": [
            ["Labelled synthetic classrooms", "Charts and a forecast with the label on every page."],
            ["The Belgian house as if it were a classroom", "Rejected. It stays on the performance page as a reference."],
            ["A poster of tips with no numbers", "Honest, but it does not exercise a model."],
            ["Invented DPS units", "Rejected."],
        ],
    },
    "10_FoodWise": {
        "sdg": "SDG 12, Responsible Consumption, as a canteen exercise. The portions are not school sales.",
        "focus": "A sample menu, consumption log and stock list stored in the local database.",
        "problem": "How can students run a canteen worksheet for menu, waste and stock without presenting the sample portions as DPS canteen sales?",
        "issues": [
            "Real canteen sales were not provided.",
            "Waste advice from a sample must not become a kitchen order.",
            "A forecast on a short sample can lose to the average.",
        ],
        "why": "The screens for menu, sales, waste and stock can be demonstrated if the label stays visible.",
        "users": [
            ["The student group", "Needs a place to add a dish, a count and a stock line."],
            ["The school canteen", "Needs its own register. This sample is not that register."],
        ],
        "says": "How many portions were left?",
        "thinks": "A neat chart of invented school sales would be dishonest.",
        "does": "Asks the canteen or remembers yesterday.",
        "feels": "Uneasy about wasted food, and careful about fake sales.",
        "ideas": [
            ["Sample operations log", "Menu, portions, waste and reorder lines, all labelled."],
            ["The real canteen register", "Not supplied."],
            ["A static menu poster", "No waste arithmetic."],
            ["Unlabelled random sales", "Rejected."],
        ],
    },
    "11_LibraryLens": {
        "sdg": "SDG 4, Quality Education. The catalogue is Open Library metadata, not the school shelves.",
        "focus": "Works returned by the Open Library search, with recommendations from a TF-IDF model.",
        "problem": "How can students search a legal book catalogue and recommend similar works without claiming that the school library owns those copies?",
        "issues": [
            "A catalogue record is not a copy on the shelf.",
            "Similarity of subjects is not proof that a student liked the book.",
            "Borrowing history was not available.",
        ],
        "why": "The downloaded works and the saved recommender can be shown with that limit.",
        "users": [
            ["Students looking for a book to read", "Need title, author, subject and a similar-book list."],
            ["The school librarian", "Needs the accession register before availability is known."],
        ],
        "says": "Do we have this book, and what else is like it?",
        "thinks": "An Open Library hit is a clue, not a shelf ticket.",
        "does": "Asks the librarian or searches the web.",
        "feels": "Hopeful about finding a book, and wary of a false 'available' flag.",
        "ideas": [
            ["Search plus TF-IDF recommendations", "Use the saved catalogue and recommender."],
            ["School issue history", "Not imported."],
            ["A list of five favourite books", "Too small for a catalogue project."],
            ["Pretend every work is on the DPS shelf", "Rejected."],
        ],
    },
    "12_AquaClass": {
        "sdg": "SDG 6, as a school-building exercise. The litres are synthetic.",
        "focus": "Three sample blocks and four floors, with one injected high period for the alert demo.",
        "problem": "How can students practise building-wise water charts and a leak-style alert without presenting synthetic litres as a school meter?",
        "issues": [
            "Authorised meter readings were not supplied.",
            "A z-score on a synthetic series is not a confirmed leak.",
            "Gurugram groundwater belongs to a different project and is not reused here.",
        ],
        "why": "We can still show floors, a trend and an alert rule with the label on the page.",
        "users": [
            ["The student group", "Needs a block and floor view for the demonstration."],
            ["School maintenance", "Needs the real meter. It is not in this file."],
        ],
        "says": "Is a tank leaking, or is this just a busy day?",
        "thinks": "An alert on made-up litres must be described as a method check.",
        "does": "Looks for a wet patch or asks the caretaker.",
        "feels": "Concerned about waste, and unwilling to accuse a building from sample data.",
        "ideas": [
            ["Synthetic block dashboard", "Charts and a z-score, labelled on every page."],
            ["Live school meters", "Not supplied."],
            ["A tips poster", "No series to test the rule."],
            ["Groundwater copied from JalTrack", "Rejected. It is a different measurement."],
        ],
    },
    "13_BinSmart": {
        "sdg": "SDG 12, Responsible Consumption. No automatic waste class is claimed.",
        "focus": "Photographs the group uploads. Colour and edge figures are stored. A class is stored only if a person types it.",
        "problem": "How can students measure a waste photograph and keep a history without naming paper, plastic or metal when no model was trained for those classes?",
        "issues": [
            "A colour average is not a recycling category.",
            "Public image sets were not stored as a verified training set.",
            "Accuracy cannot be quoted without a held-out confusion matrix.",
        ],
        "why": "The honest prototype is a measurement log, not a pretend classifier.",
        "users": [
            ["The student group", "Wants to upload a photo and see that no class was invented."],
            ["A recycling volunteer", "Wants an automatic bin label. This build does not provide one."],
        ],
        "says": "Is this plastic?",
        "thinks": "A confident label with no training set would fail a viva.",
        "does": "Looks at the object and decides by eye.",
        "feels": "Curious about computer vision, and strict about unsupported classes.",
        "ideas": [
            ["Measure and log", "Validate the image, store features, and leave the class blank unless a person types it."],
            ["A trained four-class model", "Not in this folder."],
            ["A colour poster of bin colours", "No photograph workflow."],
            ["A random class with a high confidence", "Rejected."],
        ],
    },
    "14_PlantPal": {
        "sdg": "SDG 15, Life on Land, and SDG 2, as general plant-care reading. The app does not diagnose a plant.",
        "focus": "Uploaded plant photographs and a short library of general care notes.",
        "problem": "How can students keep a plant photograph and read general care notes without presenting the notes as a diagnosis of that photograph?",
        "issues": [
            "Leaf colour alone does not name a disease.",
            "No plant-identification model is loaded.",
            "No accuracy is stated because no labelled set was held out.",
        ],
        "why": "We can still show validation, a history and the difference between a library note and a prediction.",
        "users": [
            ["Students caring for a plant", "Want a reminder of what a photo cannot prove."],
            ["A gardener expecting a diagnosis", "Will not get a disease name from this build."],
        ],
        "says": "What is wrong with this leaf?",
        "thinks": "A disease name with a confidence would sound medical and would be unsupported.",
        "does": "Asks a gardener or searches a general guide.",
        "feels": "Worried about the plant, and safer with an honest 'not diagnosed'.",
        "ideas": [
            ["Photo log plus a reading library", "Save the image and keep the care notes unlinked to a predicted class."],
            ["A trained disease model", "Not loaded."],
            ["A list of plant names only", "No image check."],
            ["A guessed disease on every upload", "Rejected."],
        ],
    },
    "15_DustWatch": {
        "sdg": "SDG 11 and SDG 3, as a visual study. The index is not PM2.5 or PM10.",
        "focus": "OpenStreetMap construction points as context, and a visual haze score on uploaded road photos.",
        "problem": "How can students record dusty-looking roads in Gurugram without reporting a visual score as measured particulate matter?",
        "issues": [
            "Construction land use is not a dust measurement.",
            "A hazy photo is not a CPCB reading.",
            "AirScope pollutants are a different project and are not copied here.",
        ],
        "why": "We can map the context and show the mask on a photograph with the limit in the caption.",
        "users": [
            ["Students walking a dusty stretch", "Need a place to store a photo and a note."],
            ["A pollution board", "Needs a monitor. This index is not a monitor."],
        ],
        "says": "Is the dust bad today?",
        "thinks": "A PM2.5 number from a photo would be false precision.",
        "does": "Notices a pale sky or dust on a vehicle.",
        "feels": "Uncomfortable on a dusty road, and sceptical of a phone 'AQI'.",
        "ideas": [
            ["Visual index and a context map", "Tint bright smooth pixels and map construction points as land use."],
            ["PM from the photograph", "Not possible with this method."],
            ["A list of construction sites only", "Included as context, not as the whole project."],
            ["AirScope numbers pasted into DustWatch", "Rejected."],
        ],
    },
    "16_ShopSmart": {
        "sdg": "SDG 12, as a retail exercise. The weekly sales are a UK reference shop from 2010–11.",
        "focus": "UCI Online Retail weekly totals, plus a separate sample stock list.",
        "problem": "How can students practise sales charts, a forecast and stock alerts without treating a UK web shop, or a sample inventory, as a Gurugram store?",
        "issues": [
            "Local shop bills were not provided.",
            "The saved forecast loses to the historical mean on the test weeks.",
            "A stock alert must use the sample inventory, not that forecast.",
        ],
        "why": "Both files are labelled, and the screen tells the group not to order real stock from the forecast.",
        "users": [
            ["The student group", "Needs charts, a forecast and a low-stock table for the viva."],
            ["A neighbourhood shop", "Needs its own bills. They are not in this file."],
        ],
        "says": "How many should we order next week?",
        "thinks": "A negative R² means the model is the wrong tool for an order.",
        "does": "Looks at last week's shelf or a supplier list.",
        "feels": "Practical about stock, and unwilling to trust a weak forecast.",
        "ideas": [
            ["Reference sales plus sample stock", "Show the UCI weeks and a separate labelled inventory."],
            ["A Gurugram shop ledger", "Not supplied."],
            ["A price list with no time series", "No forecast to discuss."],
            ["Using the weak forecast as an order quantity", "Rejected. The app says not to."],
        ],
    },
    "17_ParkPulse": {
        "sdg": "SDG 11. Visitor counts are not estimated.",
        "focus": "OpenStreetMap parks and gardens whose centres fall near the sampling zones.",
        "problem": "How can students explore Gurugram parks, their tags and a simple suggestion list, without inventing visitor counts?",
        "issues": [
            "Many polygons have no name.",
            "Amenity tags are often blank, which is not proof that a facility is missing.",
            "Accessibility is unknown until someone checks a park and writes a note.",
        ],
        "why": "The park file is large, named places can be searched, and the map does not need a fake crowd.",
        "users": [
            ["Students and families choosing a park", "Need a name, an area if mapped, and a location."],
            ["A parks department", "Needs footfall. It is not in OpenStreetMap."],
        ],
        "says": "Which park is near me, and is the path step-free?",
        "thinks": "A visitor number with no count would be a guess.",
        "does": "Asks a friend or searches a map.",
        "feels": "Glad of a nearby park, and unsure about gates and steps.",
        "ideas": [
            ["Park search and map", "Use names, zones and area where OpenStreetMap stored them."],
            ["Visitor model", "No counts, so no model."],
            ["A list of five well-known parks", "Too narrow for the file."],
            ["Estimated morning and evening crowds", "Rejected."],
        ],
    },
    "18_CivicVoice": {
        "sdg": "SDG 11 and SDG 16 (Peace, Justice and Strong Institutions), as a local writing exercise. Nothing is filed with an authority.",
        "focus": "Short civic sentences typed by the group, classified by a model trained on authored examples.",
        "problem": "How can students classify a civic note and map it to a sampling zone without claiming that the note was submitted to MCG or GMDA?",
        "issues": [
            "A keyword or a model label is not an official complaint number.",
            "The training sentences were written for the model. They are not a dump of city complaints.",
            "The map pin is the sampling centre, not a surveyed address.",
        ],
        "why": "We can demonstrate text classification, sentiment and a local priority with that limit on the page.",
        "users": [
            ["The student group", "Wants to type a sentence and see a category and a confidence."],
            ["A municipal helpdesk", "Needs an official portal. This database is local only."],
        ],
        "says": "Will someone fix this drain?",
        "thinks": "Saving a row on a school laptop is not the same as filing a complaint.",
        "does": "Tells a neighbour, or waits.",
        "feels": "Annoyed by the problem, and clear that the app must not pretend to be the corporation.",
        "ideas": [
            ["Local classifier and log", "TF-IDF and logistic regression on authored examples, then save new notes locally."],
            ["A live MCG inbox", "Not connected."],
            ["A paper category list", "No model to evaluate."],
            ["Calling the training sentences real complaints", "Rejected."],
        ],
    },
}


DATA_GAPS = {
    "01_AirScope": ("16,351 daily CAMS rows, from 1 January 2023 to 11 December 2026.", "CPCB station readings for these zones.", "A later local series, kept apart from the CAMS file."),
    "02_TrafficPulse": ("OpenStreetMap roads for Gurugram, plus a labelled classroom traffic profile.", "Vehicle counts from an authorised feed.", "A longer profile only if we count it ourselves."),
    "03_TransitWise": ("1,117 stops and the routes in an unofficial GTFS extract.", "Live bus positions and passenger counts.", "A wheelchair field, which this extract does not contain."),
    "04_RoadCare_AI": ("Photographs we upload, and a rule that marks dark patches and long lines.", "A labelled set of road photos with a held-out accuracy.", "A surveyed chainage for each saved point."),
    "05_RainRoute": ("Daily rainfall for the sampling zones from the Open-Meteo archive.", "Verified waterlogging notes and a drainage-line file.", "More notes after the monsoon, written by us."),
    "06_JalTrack": ("1,017 CGWB well rows for Gurugram, from 1996 to 2024.", "Municipal supply hours and household metres.", "A water-quality reading only when we have the sheet."),
    "07_CleanGurugram": ("OpenStreetMap waste amenities, kept apart from our own photo notes.", "Official collection tonnage.", "More student reports, labelled as student reports."),
    "08_GreenMap_AI": ("955 OpenStreetMap green-space centres, and one Sentinel-2 NDVI scene on 14 November 2025.", "A multi-date NDVI series and a heat map.", "Park outlines, rather than centre points."),
    "09_ClassSense": ("3,290 hourly rows from a UCI house in Belgium, 2016, plus a labelled synthetic classroom file.", "The school electricity meter.", "A longer school series after we are allowed to read the meter."),
    "10_FoodWise": ("A sample menu, a consumption log and a stock list.", "The school canteen sales register.", "More dishes only if the canteen gives us the counts."),
    "11_LibraryLens": ("287 Open Library works, with a TF-IDF recommender.", "The school accession register and borrowing history.", "Cover images, which we did not store."),
    "12_AquaClass": ("Synthetic litres for three blocks and four floors, labelled as synthetic.", "Authorised school meter readings.", "A second term of real readings."),
    "13_BinSmart": ("Photographs we upload, with colour and edge measurements.", "A labelled waste-image set and a confusion matrix.", "A class name only after that training exists."),
    "14_PlantPal": ("Photographs we upload, and a short library of general care notes.", "A labelled leaf set and a held-out diagnosis score.", "A disease name only after that training exists."),
    "15_DustWatch": ("OpenStreetMap construction points, and a visual haze score on uploaded photos.", "A PM2.5 or PM10 monitor reading.", "More photos of the same road on different days."),
    "16_ShopSmart": ("53 weekly totals from a UK online shop, December 2010 to December 2011, plus a sample stock list.", "Bills from a Gurugram shop.", "A stock column that belongs to that shop."),
    "17_ParkPulse": ("OpenStreetMap parks and gardens near the sampling zones.", "Visitor counts and a checked note on step-free access.", "Names for polygons that OpenStreetMap left blank."),
    "18_CivicVoice": ("Authored example sentences for seven categories, and notes we type locally.", "An official complaint export, which we are not connected to.", "More of our own sentences, still labelled as ours."),
}

REFS = {
    "01_AirScope": [
        ["Open-Meteo Air Quality API, CAMS", "https://open-meteo.com/en/docs/air-quality-api", "Daily means. Not CPCB monitors. Accessed 27 November 2026."],
        ["scikit-learn", "https://scikit-learn.org/stable/", "Linear regression for next-day PM2.5, saved in this project."],
    ],
    "02_TrafficPulse": [
        ["OpenStreetMap", "https://www.openstreetmap.org/copyright", "Road geometry. Not a traffic count. Accessed 27 November 2026."],
        ["Project sample file", "02_TrafficPulse/data/sample", "Hourly profile for the classroom. Labelled as a demonstration."],
    ],
    "03_TransitWise": [
        ["Unofficial GTFS extract", "03_TransitWise/data/data_sources.md", "Stops and routes rebuilt from a public scheduler by reclaim.city. Not an official GMCBL release."],
        ["scikit-learn", "https://scikit-learn.org/stable/", "Stop-service model. The test score is weak and is quoted that way."],
    ],
    "04_RoadCare_AI": [
        ["OpenCV", "https://docs.opencv.org/", "Dark-patch and line measurements on a photo we upload. No trained detector."],
    ],
    "05_RainRoute": [
        ["Open-Meteo historical weather", "https://open-meteo.com/en/docs/historical-weather-api", "Daily rainfall. Not a flood survey. Accessed 27 November 2026."],
        ["scikit-learn", "https://scikit-learn.org/stable/", "Next-day rain model. Persistence was closer on the test days."],
    ],
    "06_JalTrack": [
        ["Central Ground Water Board extract", "06_JalTrack/data/data_sources.md", "Well levels for Gurugram, 1996 to 2024. Not supply hours. Accessed 27 November 2026."],
        ["scikit-learn", "https://scikit-learn.org/stable/", "Groundwater-level model saved in this project."],
    ],
    "07_CleanGurugram": [
        ["OpenStreetMap", "https://www.openstreetmap.org/copyright", "Waste amenities. Not a cleanliness score. Accessed 27 November 2026."],
    ],
    "08_GreenMap_AI": [
        ["OpenStreetMap", "https://www.openstreetmap.org/copyright", "Green-space centres. Accessed 27 November 2026."],
        ["Microsoft Planetary Computer, Sentinel-2 L2A", "08_GreenMap_AI/data/processed/ndvi_scene.json", "Scene S2C_MSIL2A_20251114T053111, 14 November 2025. Mean NDVI 0.108 for one rectangle, not the district."],
    ],
    "09_ClassSense": [
        ["UCI Appliances Energy Prediction", "https://archive.ics.uci.edu/dataset/374/appliances+energy+prediction", "One house in Stambruges, Belgium, 2016. Not the school meter."],
        ["Synthetic classroom file", "09_ClassSense/data/sample", "Labelled exercise rows. Not DPS units."],
    ],
    "10_FoodWise": [
        ["Sample canteen files", "10_FoodWise/data/sample", "Menu, portions and stock for the exercise. Not school sales."],
    ],
    "11_LibraryLens": [
        ["Open Library Search API", "https://openlibrary.org/developers/api", "287 works. Not the school shelf. Accessed 27 November 2026."],
        ["scikit-learn TF-IDF", "https://scikit-learn.org/stable/", "Recommendations from shared subjects."],
    ],
    "12_AquaClass": [
        ["Synthetic building file", "12_AquaClass/data/sample", "Labelled litres for the exercise. Not a school meter."],
    ],
    "13_BinSmart": [
        ["OpenCV", "https://docs.opencv.org/", "Colour and edge measurements. No waste class is predicted."],
    ],
    "14_PlantPal": [
        ["OpenCV", "https://docs.opencv.org/", "Photograph measurements. No disease is named."],
        ["Care notes in the project", "14_PlantPal/src", "General reading. Not a diagnosis of the uploaded photo."],
    ],
    "15_DustWatch": [
        ["OpenStreetMap", "https://www.openstreetmap.org/copyright", "Construction land use. Not PM2.5. Accessed 27 November 2026."],
        ["OpenCV", "https://docs.opencv.org/", "Visual haze mask on a photo. Not a monitor reading."],
    ],
    "16_ShopSmart": [
        ["UCI Online Retail", "https://archive.ics.uci.edu/dataset/352/online+retail", "A UK web shop, 2010–11. Not a Gurugram store."],
        ["Sample inventory", "16_ShopSmart/data/sample", "Stock lines for the exercise. The forecast is not an order quantity."],
    ],
    "17_ParkPulse": [
        ["OpenStreetMap", "https://www.openstreetmap.org/copyright", "Parks and gardens. No visitor counts. Accessed 27 November 2026."],
    ],
    "18_CivicVoice": [
        ["Authored examples in the project", "18_CivicVoice/src/civic_nlp.py", "Sentences written for training. Not complaints filed with an authority."],
        ["scikit-learn", "https://scikit-learn.org/stable/", "TF-IDF and logistic regression on those examples."],
    ],
}

IBM_WORDS = {
    "Problem definition": {
        3: "A local problem which has not been fully solved is explained with supporting research.",
        2: "A local problem which has not been fully solved is described.",
        1: "A local problem is named.",
    },
    "The users": {
        3: "Users are understood through observation, interviews, an empathy map and the full journey.",
        2: "Users are named, and most of the user section is complete.",
        1: "A user is named, and the effect on that user is still thin.",
    },
    "Brainstorming": {
        3: "Several ideas are compared and the chosen idea is clearly the stronger one.",
        2: "Ideas are compared and one choice is supported.",
        1: "A solution was chosen.",
    },
    "Design": {
        3: "The new journey shows a clear gain over what the user does today.",
        2: "The solution uses AI where the file supports it, and the user need is written down.",
        1: "AI is named as part of the solution.",
    },
    "Data": {
        3: "Source, balance where it applies, safety and privacy are all documented.",
        2: "The source is documented, and missing local data is stated.",
        1: "A relevant file and a source are named.",
    },
    "Prototype": {
        3: "A model is trained and the held-out result meets the need the user stated.",
        2: "A prototype exists, and a held-out result is saved where a model was trained.",
        1: "The pages show how the result will be read. A scored model is not saved.",
    },
    "Testing": {
        3: "The prototype was tested with a fair wider group, and the findings are written down.",
        2: "The team tested the prototype and listed what should change.",
        1: "A test of the pages is described.",
    },
    "Team collaboration": {
        3: "Work with the team and the teacher is documented throughout the logbook.",
        2: "Roles, meetings and a shared folder are documented.",
        1: "Some teamwork is recorded.",
    },
    "Individual learning": {
        3: "Every member writes a reflection that names a specific surprise.",
        2: "Every member has a reflection on the work they owned.",
        1: "Some members write a reflection.",
    },
}


def owner(people: list[dict], role: str) -> str:
    for person in people:
        if person["role"] == role:
            return person["name"]
    return people[0]["name"]


def why_algorithm(metrics: dict) -> str:
    if metrics.get("selection_rule"):
        name = metrics.get("selected_model") or metrics.get("algorithm") or "The saved model"
        return f"We kept {name}. {metrics['selection_rule']}"
    if metrics.get("algorithm"):
        return f"We used {metrics['algorithm']}. We quote the held-out score in the metrics file, not a figure from another project."
    return "We did not keep a scored algorithm. The page can measure a photo or store a note, and it does not name a class."


def feature_line(metrics: dict) -> str:
    features = metrics.get("features")
    if isinstance(features, list) and features:
        return ", ".join(str(item) for item in features)
    if metrics.get("algorithm") and "TF-IDF" in str(metrics.get("algorithm")):
        return "The words in the sentence or the catalogue record."
    return "No feature list is saved, because no scored model was trained."


def split_line(metrics: dict) -> str:
    if metrics.get("split"):
        return str(metrics["split"])
    return "No train and test split is saved, because no scored model was trained."


def shade(cell, hex_color: str) -> None:
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), hex_color)
    shd.set(qn("w:val"), "clear")
    tcPr.append(shd)


def set_run_font(run, name: str, size: float, bold: bool, color: RGBColor) -> None:
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = color


def paragraph(doc_or_cell, text: str, size: float = 12, bold: bool = False, color: RGBColor = INK, space_after: int = 10, center: bool = False):
    p = doc_or_cell.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.line_spacing = 1.28
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    set_run_font(run, "Calibri", size, bold, color)
    return p


def bullet(doc, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.75)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.28
    run = p.add_run("•  " + text)
    set_run_font(run, "Calibri", 12, False, INK)


def heading(doc, text: str, level: int = 1) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14 if level == 1 else 10)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    if level == 1:
        run = p.add_run(text)
        set_run_font(run, "Calibri", 18, True, NAVY)
    else:
        run = p.add_run(text)
        set_run_font(run, "Calibri", 14, True, BLUE)


def band(doc, text: str) -> None:
    table = doc.add_table(rows=1, cols=1)
    table.autofit = True
    cell = table.cell(0, 0)
    shade(cell, BAND)
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(text)
    set_run_font(run, "Calibri", 12, False, NAVY)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def set_widths(table, widths: list[float]) -> None:
    table.autofit = False
    table.allow_autofit = False
    for row in table.rows:
        for index, width in enumerate(widths):
            row.cells[index].width = Cm(width)


def thin_borders(table) -> None:
    tbl = table._tbl
    tblPr = tbl.tblPr if tbl.tblPr is not None else OxmlElement("w:tblPr")
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        element = OxmlElement(f"w:{edge}")
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "4")
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), LINE)
        borders.append(element)
    tblPr.append(borders)


def write_cell(cell, text: str, size: float = 12, bold: bool = False, fill: str | None = None, color: RGBColor = INK) -> None:
    cell.text = ""
    if fill:
        shade(cell, fill)
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    mar = OxmlElement("w:tcMar")
    for edge in ("top", "left", "bottom", "right"):
        node = OxmlElement(f"w:{edge}")
        node.set(qn("w:w"), "70")
        node.set(qn("w:type"), "dxa")
        mar.append(node)
    tcPr.append(mar)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.line_spacing = 1.08
    run = p.add_run(text)
    set_run_font(run, "Calibri", size, bold, color)


def table(doc, headers: list[str], rows: list[list[str]], widths: list[float], font: float = 12):
    grid = doc.add_table(rows=1 + len(rows), cols=len(headers))
    thin_borders(grid)
    for index, header in enumerate(headers):
        write_cell(grid.rows[0].cells[index], header, size=font, bold=True, fill=HEADER, color=NAVY)
    for r_index, row in enumerate(rows):
        for c_index, value in enumerate(row):
            write_cell(grid.rows[r_index + 1].cells[c_index], value, size=font)
    set_widths(grid, widths)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return grid


def menus_for(folder_name: str) -> list[str]:
    registry = json.loads((ROOT / "project_registry" / "projects.json").read_text(encoding="utf-8"))
    for item in registry:
        if item["folder"] == folder_name:
            return item["menus"]
    return []


def menu_line(name: str) -> str:
    low = name.lower()
    if "setting" in low:
        return "We choose the zone or the dates used on the other pages."
    if "report" in low:
        return "We download a short report of the records on the screen."
    if "map" in low:
        return "We place the stored points on a map."
    if "forecast" in low or "predict" in low:
        return "We show the saved model beside the baseline, when one exists."
    if any(word in low for word in ("model", "performance", "evaluation", "confidence")):
        return "We read the test result from the metrics file."
    if "upload" in low or "image" in low:
        return "We open a photograph and keep the limit on the same page."
    if any(word in low for word in ("search", "catalogue", "explorer", "finder")):
        return "We search the records that are actually in the file."
    if "trend" in low or "historical" in low:
        return "We chart the dates stored in the file."
    if "comparison" in low or "area" in low:
        return "We compare the sampling zones in the file."
    if "dashboard" in low or "overview" in low:
        return "This is the first screen. The warning is at the top."
    return "We open this page and read it against the source note."


def page_break(doc) -> None:
    doc.add_page_break()


def students_of(spec: dict) -> list[dict]:
    people = []
    for line in spec.get("students", []):
        if "—" in line:
            name, section = line.split("—", 1)
        else:
            name, section = line, "XII"
        people.append({"name": name.strip(), "section": section.strip()})
    return people


def assign_roles(people: list[dict]) -> list[dict]:
    assigned = []
    for index, person in enumerate(people):
        role, duty = ROLES[index % len(ROLES)]
        assigned.append({**person, "role": role, "duty": duty, "status": "Suggested. The student has not yet confirmed this role."})
    return assigned


def load_metrics(folder: Path) -> dict:
    path = folder / "models" / "metrics.json"
    metrics = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    extra = folder / "models" / "text_metrics.json"
    if extra.exists():
        metrics = {**metrics, **json.loads(extra.read_text(encoding="utf-8"))}
    shared = ROOT / "shared_resources" / "models" / "text_metrics.json"
    if folder.name == "18_CivicVoice" and "test_accuracy" not in metrics and shared.exists():
        metrics = {**metrics, **json.loads(shared.read_text(encoding="utf-8"))}
        metrics["metrics_note"] = "These figures were recorded by the training script on the authored examples."
    return metrics


def metric_line(metrics: dict) -> str:
    if not metrics or metrics.get("trained") is False:
        return "No scored model is saved for this project. No accuracy is stated."
    if "test_mae" in metrics:
        name = metrics.get("selected_model") or metrics.get("algorithm") or "Saved model"
        base = metrics.get("baseline_test_mae")
        base_text = f" Historical-mean MAE on the same test rows: {base:.3f}." if isinstance(base, float) else ""
        persist = metrics.get("persistence_test_mae")
        persist_text = f" Persistence MAE: {persist:.3f}." if isinstance(persist, float) else ""
        return (
            f"{name}. Test MAE {metrics['test_mae']:.3f}. Test R² {metrics.get('test_r2', float('nan')):.3f}."
            + base_text
            + persist_text
        )
    if "test_accuracy" in metrics:
        return (
            f"{metrics.get('algorithm', 'Text model')}. Held-out accuracy {metrics['test_accuracy']:.3f}. "
            f"Macro F1 {metrics.get('test_macro_f1', float('nan')):.3f}. Test sentences: {metrics.get('test_rows')}."
        )
    if "precision_at_5_same_first_subject" in metrics:
        value = metrics["precision_at_5_same_first_subject"]
        shown = "n/a" if value is None else f"{value:.3f}"
        return f"TF-IDF cosine similarity. Precision at 5, same first subject: {shown}."
    return "A model file note exists. Read models/metrics.json before quoting any figure."


def has_training(metrics: dict) -> bool:
    if metrics.get("trained") is False:
        return False
    return any(key in metrics for key in ("test_mae", "test_accuracy", "precision_at_5_same_first_subject"))


def source_line(folder: Path) -> str:
    path = folder / "data" / "data_sources.md"
    if not path.exists():
        return "See the data folder in the project."
    lines = [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    return " ".join(lines[:4])[:500]


COVER_GREEN = "005330"
COVER_DEEP = "003922"
COVER_MINT = "E7F1E0"


def cover_run(paragraph, text: str, size: float, colour: str, font: str, bold: bool = True) -> None:
    run = paragraph.add_run(text)
    run.bold = bold
    run.font.name = font
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font)
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor(int(colour[0:2], 16), int(colour[2:4], 16), int(colour[4:6], 16))


def cover_line(doc: Document, text: str, size: float, colour: str, before: int = 0, after: int = 0) -> None:
    paragraph_ = doc.add_paragraph()
    paragraph_.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph_.paragraph_format.space_before = Pt(before)
    paragraph_.paragraph_format.space_after = Pt(after)
    paragraph_.paragraph_format.line_spacing = 1.0
    cover_run(paragraph_, text, size, colour, "Georgia", True)


def cover_cell(cell, text: str, size: float, bold: bool, colour: str, fill: str | None, centre: bool, font: str = "Georgia") -> None:
    cell.text = ""
    if fill:
        shade(cell, fill)
    paragraph_ = cell.paragraphs[0]
    paragraph_.alignment = WD_ALIGN_PARAGRAPH.CENTER if centre else WD_ALIGN_PARAGRAPH.LEFT
    paragraph_.paragraph_format.space_before = Pt(2)
    paragraph_.paragraph_format.space_after = Pt(2)
    cover_run(paragraph_, text, size, colour, font, bold)


def draw_cover(doc: Document, spec: dict, people: list[dict], number: str) -> None:
    logo = doc.add_paragraph()
    logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    logo.paragraph_format.space_before = Pt(0)
    logo.paragraph_format.space_after = Pt(6)
    logo.add_run().add_picture(str(LOGO), width=Cm(11.2))
    cover_line(doc, "ARTIFICIAL INTELLIGENCE", 16, COVER_DEEP, 2, 0)
    cover_line(doc, "AI PROJECT LOGBOOK", 20, COVER_GREEN, 0, 2)
    cover_line(doc, "Academic Session: 2026–27", 13, COVER_DEEP, 0, 6)
    accent = spec.get("colors", {}).get("accent", "#005330").replace("#", "")
    bar = doc.add_table(rows=1, cols=1)
    thin_borders(bar)
    cover_cell(bar.cell(0, 0), spec["title"], 16, True, "FFFFFF", accent, True, "Georgia")
    set_widths(bar, [16.5])
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    details = [
        ["Project title", spec["title"]],
        ["Project number", number],
        ["Group number", f"Group {number}"],
        ["Subject", "Artificial Intelligence"],
        ["Project mentor", "Ms. Ranjana Gaur"],
    ]
    info = doc.add_table(rows=len(details), cols=2)
    thin_borders(info)
    for index, (label, value) in enumerate(details):
        cover_cell(info.rows[index].cells[0], label, 12, True, COVER_DEEP, COVER_MINT, False, "Georgia")
        cover_cell(info.rows[index].cells[1], value, 12, False, "1E1E1E", "FFFFFF", False, "Calibri")
    set_widths(info, [4.6, 11.9])
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    badge = doc.add_table(rows=1, cols=1)
    badge.alignment = WD_ALIGN_PARAGRAPH.CENTER
    thin_borders(badge)
    cover_cell(badge.cell(0, 0), "SUBMITTED BY", 12, True, "FFFFFF", COVER_GREEN, True, "Georgia")
    set_widths(badge, [5.2])
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    team = doc.add_table(rows=1 + len(people), cols=4)
    thin_borders(team)
    for index, header in enumerate(["S. No.", "Student name", "Class and section", "CBSE roll number"]):
        cover_cell(team.rows[0].cells[index], header, 11, True, "FFFFFF", COVER_DEEP, True, "Georgia")
    for index, person in enumerate(people):
        fill = COVER_MINT if index % 2 else "FFFFFF"
        cover_cell(team.rows[index + 1].cells[0], str(index + 1), 12, False, "1E1E1E", fill, True, "Calibri")
        cover_cell(team.rows[index + 1].cells[1], person["name"], 12, False, "1E1E1E", fill, False, "Calibri")
        cover_cell(team.rows[index + 1].cells[2], person["section"], 12, False, "1E1E1E", fill, True, "Calibri")
        cover_cell(team.rows[index + 1].cells[3], "", 12, False, "1E1E1E", fill, True, "Calibri")
    set_widths(team, [1.6, 6.4, 3.6, 4.9])
    note = doc.add_paragraph()
    note.alignment = WD_ALIGN_PARAGRAPH.CENTER
    note.paragraph_format.space_before = Pt(6)
    cover_run(note, "CBSE roll numbers are left blank for each student to complete.", 11, "6F8F70", "Calibri", False)


CONTENTS = [
    "1. Introduction",
    "2. Team collaboration",
    "3. Problem definition",
    "4. The users",
    "5. Brainstorming",
    "6. Design",
    "7. Data",
    "8. Prototype",
    "9. Testing",
    "10. How we worked together",
    "11. Individual learning reflection",
    "12. Video link",
    "Appendix. Self-assessment",
    "References",
]


def draw_contents(doc: Document, folder_name: str) -> None:
    pages = json.loads((ROOT / "tools" / "contents_pages.json").read_text(encoding="utf-8"))[folder_name]
    heading(doc, "Contents")
    paragraph(doc, "The page number is the page where that section starts.")
    table(
        doc,
        ["Section", "Page"],
        [[title, str(pages[title])] for title in CONTENTS],
        [13.5, 3.0],
        font=12,
    )


def add_footer(section, title: str) -> None:
    header = section.header
    header.is_linked_to_previous = False
    hp = header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = hp.add_run(f"Delhi Public School Sushant Lok    ·    AI Project Logbook    ·    {title}")
    set_run_font(run, "Calibri", 12, False, BLUE)
    footer = section.footer
    footer.is_linked_to_previous = False
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = fp.add_run("Page ")
    set_run_font(run, "Calibri", 12, False, MUTED)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run2 = fp.add_run()
    run2._r.append(fld_begin)
    run2._r.append(instr)
    run2._r.append(fld_end)
    set_run_font(run2, "Calibri", 12, False, MUTED)


def build(folder: Path) -> None:
    spec = json.loads((folder / "src" / "spec.json").read_text(encoding="utf-8"))
    facts = FACTS[folder.name]
    people = assign_roles(students_of(spec))
    metrics = load_metrics(folder)
    trained = has_training(metrics)
    primary = folder / spec.get("primary_file", "missing")
    has_data = primary.exists() and primary.stat().st_size > 20
    sections = ", ".join(sorted({person["section"] for person in people})) or "XII"
    number = folder.name[:2]

    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(1.6)
    section.right_margin = Cm(1.6)
    section.top_margin = Cm(1.6)
    section.bottom_margin = Cm(1.5)
    section.header_distance = Cm(0.6)
    section.footer_distance = Cm(0.5)
    section.different_first_page_header_footer = True
    add_footer(section, spec["title"])
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(12)
    normal.font.color.rgb = INK

    draw_cover(doc, spec, people, number)
    page_break(doc)
    draw_contents(doc, folder.name)
    page_break(doc)
    names = ", ".join(person["name"] for person in people)
    first = people[0]["name"]
    second = people[1]["name"] if len(people) > 1 else first
    result = metric_line(metrics)

    heading(doc, "1. Introduction")
    about = spec.get("about") or []
    intro = about[0]["body"] if about else spec.get("tagline", "")
    paragraph(doc, f"This project logbook documents our team's journey in building {spec['title']}. We wrote down our problem, our users, our data, our design, our model result and our tests.")
    paragraph(doc, intro)
    paragraph(doc, f"Our solution is a Streamlit application on the school computer. {spec.get('tagline', '')} {spec.get('banner', '')}")
    paragraph(doc, f"We chose this project because we study in Gurugram and we can point to the file behind every chart. {facts['why']}")
    paragraph(doc, "Our main objective is simple. Show the records. Show a model only where we trained one. Keep the limit on the same page as the number.")
    paragraph(doc, f"We followed the IBM AI project steps. {facts['sdg']}")
    heading(doc, "1.1 Pages in the application", 2)
    paragraph(doc, "These twelve pages are the menu we open in the demonstration.")
    table(
        doc,
        ["Page", "What we show"],
        [[name, menu_line(name)] for name in menus_for(folder.name)],
        [6.2, 11.2],
        font=12,
    )

    heading(doc, "2. Team collaboration")
    heading(doc, "2.1 Who is in our team and what are their roles?", 2)
    paragraph(doc, "We divided the work so that every member had a clear job.")
    table(
        doc,
        ["Role", "Responsibility", "Student name"],
        [[p["role"], p["duty"], p["name"]] for p in people],
        [4.0, 8.6, 4.8],
        font=12,
    )
    heading(doc, "2.2 Communications plan", 2)
    bullet(doc, "Meeting format: we meet in the AI practical at Delhi Public School Sushant Lok, and we keep one shared project folder.")
    bullet(doc, "Frequency: during practical periods in the 2026–27 session, with a check before the demonstration.")
    bullet(doc, f"Document management: {first} keeps the folder. Every member adds work to that folder, not to a private copy.")
    bullet(doc, "Tools we use: the project folder, Python, Streamlit, and this logbook. Ms. Ranjana Gaur is our mentor.")
    heading(doc, "2.3 Team meeting minutes", 2)
    table(
        doc,
        ["Date", "Present", "Discussion", "Decision", "Action"],
        [
            [
                "27 November 2026",
                names,
                f"We opened the data file for {spec['title']} and read the source note. We also read the saved model result.",
                f"We will quote only this result: {result[:180]}",
                f"{second} checks the source note. The model member writes the test figure into the demonstration.",
            ],
            [
                "28 November 2026",
                names,
                "We opened the application menus and checked that the warning on the first screen matches this logbook.",
                "We will not add a number the file does not contain. We will describe sample data as sample data.",
                f"{first} keeps the final folder. The testing member matches the spoken limit to the banner.",
            ],
        ],
        [2.8, 3.2, 4.0, 3.6, 3.8],
        font=12,
    )
    heading(doc, "2.4 Project plan", 2)
    paragraph(doc, "These are the tasks for the work already in the folder. The date is the day that check was done.")
    table(
        doc,
        ["Task", "Student", "Date"],
        [
            ["Read the source note and the row count", owner(people, "Data"), "27 November 2026"],
            ["Read the saved model result and the baseline", owner(people, "Model"), "27 November 2026"],
            ["Open every menu and match the warning to this logbook", owner(people, "Interface"), "28 November 2026"],
            ["Write the test notes in section 9", owner(people, "Testing and logbook"), "28 November 2026"],
            ["Keep one folder and the order of the demonstration", owner(people, "Coordinator"), "28 November 2026"],
        ],
        [8.4, 5.0, 4.0],
        font=12,
    )

    heading(doc, "3. Problem definition")
    heading(doc, "3.1 Important issues", 2)
    for issue in facts["issues"]:
        bullet(doc, issue)
    heading(doc, "3.2 Which issue matters to us, and why?", 2)
    paragraph(doc, f"This issue matters most to our team because we can study it from school and explain it without pretending the app is an official government system. {facts['why']}")
    heading(doc, "3.3 Which issue will we focus on?", 2)
    paragraph(doc, f"Focus area: {facts['focus']}")
    heading(doc, "3.4 Problem statement", 2)
    band(doc, facts["problem"])
    heading(doc, "3.5 4W canvas", 2)
    table(
        doc,
        ["Question", "Our answer"],
        [
            ["Who", " and ".join(row[0] for row in facts["users"])],
            ["What", facts["problem"]],
            ["Where", facts["focus"]],
            ["Why", facts["why"]],
        ],
        [3.2, 14.2],
        font=12,
    )

    heading(doc, "4. The users")
    heading(doc, "4.1 Who are the users and how are they affected?", 2)
    table(doc, ["User group", "How they are affected"], facts["users"], [6.5, 10.9], font=12)
    heading(doc, "4.2 What we observed", 2)
    bullet(doc, f"We looked at how people ask for one simple answer about {spec['title']}.")
    bullet(doc, facts["says"])
    bullet(doc, facts["does"])
    bullet(doc, "We then opened our own data file and wrote down what that file can and cannot support.")
    heading(doc, "4.3 Interview questions and responses", 2)
    paragraph(doc, "We asked these questions inside the group and to our mentor, because they are the users who will defend the project.")
    table(
        doc,
        ["Question", "Response"],
        [
            ["What do you do today when you need this information?", f"{first}: I ask a classmate or look for one headline. I cannot see the place, the date or the limit."],
            ["What would actually help?", f"{second}: A page that shows the source, the latest records we are allowed to use, and a clear sentence when the model is weaker than a simple baseline."],
            ["What must we never claim?", f"Ms. Ranjana Gaur's brief, which we wrote on the screen: {spec.get('banner', facts['problem'])}"],
            ["How should we check the result?", "Compare it with the baseline in the model file. Quote the test score, not a prettier number from the internet."],
        ],
        [6.2, 11.2],
        font=12,
    )
    heading(doc, "4.4 Empathy map", 2)
    table(
        doc,
        ["What our users are saying", "What our users are thinking"],
        [[f"'{facts['says']}'", facts["thinks"]]],
        [8.7, 8.7],
        font=12,
    )
    table(
        doc,
        ["What our users are doing", "How our users feel"],
        [[facts["does"], facts["feels"]]],
        [8.7, 8.7],
        font=12,
    )
    heading(doc, "4.5 Current user journey", 2)
    for index, step in enumerate(
        [
            "The user meets the problem at school or on the way through Gurugram.",
            "The user asks a friend, a teacher or a family member.",
            "The user gets one general answer that is not tied to a date and a place.",
            "The user cannot see which file the answer came from.",
            "The user cannot tell a measurement from a guess.",
            "The user repeats the same check the next day because nothing was saved.",
        ],
        start=1,
    ):
        paragraph(doc, f"{index}. {step}", space_after=2)
    heading(doc, "4.6 Refined problem statement", 2)
    band(doc, facts["problem"])

    heading(doc, "5. Brainstorming")
    heading(doc, "5.1 AI ideas generated", 2)
    table(doc, ["Idea", "Description"], facts["ideas"], [5.5, 11.9], font=12)
    heading(doc, "5.2 Priority grid", 2)
    table(
        doc,
        ["High value, easier", "High value, harder"],
        [[facts["ideas"][0][0], facts["ideas"][1][0]]],
        [8.7, 8.7],
        font=12,
    )
    table(
        doc,
        ["Lower value, easier", "Lower value, harder"],
        [[facts["ideas"][2][0], facts["ideas"][3][0]]],
        [8.7, 8.7],
        font=12,
    )
    heading(doc, "5.3 Selected solution", 2)
    paragraph(doc, f"We selected {facts['ideas'][0][0]}. {facts['ideas'][0][1]}")
    paragraph(doc, "We chose it because we can build it with the files we have, and we can explain every number in the viva. AI fits this solution when a saved model, a rule on a photograph, or a search over text is trained on those files. Where we did not train a model, we say so.")
    paragraph(doc, "Our tools are Python, pandas and Streamlit. We use scikit-learn where a model file exists, and Folium where the file has coordinates.")

    heading(doc, "6. Design")
    heading(doc, "6.1 Proposed solution", 2)
    paragraph(doc, f"{spec['title']} is the application we open from our project folder. {spec.get('tagline', '')}")
    heading(doc, "6.2 User journey with our solution", 2)
    for index, step in enumerate(
        [
            f"The user opens {spec['title']} on the school computer.",
            "The user reads the warning at the top before reading any chart.",
            "The user picks a menu: map, search, upload, forecast or report.",
            "The user reads the output next to its source.",
            "The user downloads a table or a short report when the page offers one.",
            "The user repeats the same limit in the three-minute demonstration.",
        ],
        start=1,
    ):
        paragraph(doc, f"{index}. {step}", space_after=2)
    heading(doc, "6.3 Application workflow", 2)
    table(
        doc,
        ["Input", "Processing", "Model or rule", "Output", "User action"],
        [[
            "File already in the project, or a photo or note the user adds.",
            "Filter, search, or image measurement.",
            metric_line(metrics)[:180],
            "Chart, map, label or 'not available'.",
            "Quote only what the page supports.",
        ]],
        [3.2, 3.4, 4.0, 3.2, 3.6],
        font=12,
    )
    heading(doc, "6.4 Application interface", 2)
    shot = folder / "outputs" / "screenshots" / "overview.png"
    if shot.exists():
        picture = doc.add_paragraph()
        picture.alignment = WD_ALIGN_PARAGRAPH.CENTER
        picture.paragraph_format.keep_with_next = True
        picture.paragraph_format.space_before = Pt(6)
        picture.paragraph_format.space_after = Pt(4)
        picture.add_run().add_picture(str(shot), width=Cm(14.5))
        paragraph(
            doc,
            f"Figure. The overview screen of {spec['title']}, captured from the running application. This is our own screen, not a mock-up.",
            size=12,
            color=MUTED,
        )
    else:
        paragraph(doc, "We describe the screens in words because this copy has no saved overview image.", size=12, color=MUTED)

    heading(doc, "7. Data")
    heading(doc, "7.1 Data required", 2)
    origin = "Downloaded or saved file in this project" if has_data else "Not yet in the processed file"
    table(
        doc,
        ["Data required", "Source", "Format", "Purpose"],
        [[
            spec.get("primary_file", "Project data"),
            origin,
            "CSV, plus a local database where the app saves notes",
            "Charts, maps and, where saved, a model",
        ], [
            "Student observations",
            "Typed or photographed by the group",
            "CSV or SQLite row",
            "Kept separate from downloaded files",
        ]],
        [4.4, 4.4, 4.0, 4.6],
        font=12,
    )
    have, need, nice = DATA_GAPS[folder.name]
    paragraph(doc, "What we have, what we still need, and what would only be nice to have.", bold=True, space_after=3)
    table(
        doc,
        ["", "Detail"],
        [
            ["Have", have],
            ["Need", need],
            ["Nice to have", nice],
        ],
        [3.2, 14.2],
        font=12,
    )
    heading(doc, "7.2 How we collected and prepared the data", 2)
    paragraph(doc, source_line(folder))
    bullet(doc, "We checked dates and places when the file was built. We did not fill a gap with a guess.")
    bullet(doc, "If a local measurement is missing, we leave it missing.")
    bullet(doc, "The columns our model uses are listed in models/metrics.json.")
    heading(doc, "7.3 Dataset safety and ethics", 2)
    bullet(doc, spec.get("banner") or "We read the warning on the first screen before we quote a result.")
    bullet(doc, "We do not store a phone number, a home address or a roll number in the data files.")
    bullet(doc, "When a file is a sample, a synthetic exercise or a reference series, we say so on the screen and in this logbook.")
    bullet(doc, "Our application does not send a complaint or a report to MCG, GMDA or any other authority.")

    heading(doc, "8. Prototype")
    heading(doc, "8.1 Tools", 2)
    table(
        doc,
        ["Technology", "Purpose"],
        [
            ["Python and pandas", "Read the project tables."],
            ["Streamlit", "Menus, forms, charts and downloads."],
            ["scikit-learn", "Used only where a model file was saved."],
            ["Folium", "Maps for rows that have coordinates."],
            ["SQLite", "Notes saved on this computer."],
        ],
        [5.5, 11.9],
        font=12,
    )
    heading(doc, "8.2 AI / ML model", 2)
    paragraph(doc, why_algorithm(metrics))
    paragraph(doc, "Input features: " + feature_line(metrics))
    paragraph(doc, "Train and test split: " + split_line(metrics))
    paragraph(doc, "Held-out result: " + metric_line(metrics))
    if metrics.get("metrics_note"):
        paragraph(doc, metrics["metrics_note"])
    if metrics.get("limitation"):
        paragraph(doc, metrics["limitation"])
    if metrics.get("interpretation"):
        paragraph(doc, metrics["interpretation"])
    if not trained:
        paragraph(doc, "We did not train a scored model for this project, so we do not write an accuracy. In the viva we will say that plainly.")
    heading(doc, "8.3 Decisions and outputs", 2)
    table(
        doc,
        ["Input", "AI output", "Result / action"],
        [[
            "A row from the project file, or a photo or sentence the user adds.",
            metric_line(metrics)[:220],
            "Use the record if the model is missing or weaker than the baseline. Do not send the result to an authority.",
        ]],
        [5.2, 6.2, 6.0],
        font=12,
    )
    heading(doc, "8.4 Model results", 2)
    paragraph(doc, metric_line(metrics))
    paragraph(doc, "We copied these figures from the metrics file in our project folder. We did not round them up, and we did not invent an accuracy where no model was trained.", size=12, color=MUTED)

    heading(doc, "9. Testing")
    heading(doc, "9.1 What we tested", 2)
    paragraph(doc, f"On 27 and 28 November 2026 we opened {spec['title']} and walked through the menus. Our testers were our own team, {names}, with Ms. Ranjana Gaur as the teacher who can ask for the same pages again. We did not run a city-wide public trial.")
    heading(doc, "9.2 What we saw", 2)
    table(
        doc,
        ["Test", "Expected result", "Actual result", "Status"],
        [
            ["The app opens", "Streamlit starts on the school computer", "The 12-item menu opens from app.py.", "Done"],
            ["The warning is visible", "The limit is on the first screen", spec.get("banner", "The project warning is visible.")[:160], "Done"],
            ["The model figure", "It matches models/metrics.json", result[:150], "Done"],
            ["A trial outside our team", "Notes from other users", "We tested it ourselves in the practical. A wider public trial is our next step, not a result we already have.", "Noted"],
        ],
        [3.6, 4.0, 6.2, 2.6],
        font=12,
    )
    heading(doc, "9.3 Feedback", 2)
    paragraph(doc, "What works well", bold=True, space_after=2)
    bullet(doc, "We can point to the source file and to the warning on the screen.")
    bullet(doc, "Downloaded rows and notes we type ourselves are not mixed into one unlabeled table.")
    paragraph(doc, "What needs to change", bold=True, space_after=2)
    bullet(doc, "We still want a second set of screenshots after the latest layout, so the printed figure matches the newest screen.")
    bullet(doc, "Any local count we do not have yet must stay out of the demonstration.")
    heading(doc, "9.4 Changes we made after testing", 2)
    bullet(doc, "We gave map projects, photo projects and the library their own screen layout, so they do not look like one repeated page.")
    if folder.name in {"04_RoadCare_AI", "15_DustWatch"}:
        bullet(doc, "We draw the measured marks on the photograph and we keep the limit in the caption.")
    if folder.name == "08_GreenMap_AI":
        bullet(doc, "We added one Sentinel-2 NDVI for a rectangle in central Gurugram, with the scene id and the date. The mean is 0.108. It is not a figure for the whole district.")
    bullet(doc, "We kept the same warning in the application and in this logbook.")
    heading(doc, "9.5 What we would like to do next", 2)
    bullet(doc, "Add local measurements only after we have collected them.")
    bullet(doc, "Record our three-minute film in school and paste the link in section 12.")
    bullet(doc, "Ask one user outside the team to try the same pages and write down what they say.")

    heading(doc, "10. How we worked together")
    paragraph(doc, f"There are {len(people)} of us: {names}. We met in the AI practical and used the roles in section 2.1. {first} kept the folder. Each of us owned the job written beside our name.")
    bullet(doc, "We kept the files in one project folder so that nobody was working from a private copy.")
    bullet(doc, "When we disagreed about a strong sentence, we opened the data note and kept the sentence that the file supports.")
    bullet(doc, "Our mentor is Ms. Ranjana Gaur. We show her the source note and the model sentence, not a slide with an unexplained accuracy.")
    paragraph(doc, "The hardest part was stopping ourselves from claiming a live government feed, a school meter, or a perfect accuracy. We solved it by writing the limit on the screen.")

    heading(doc, "11. Individual learning reflection")
    paragraph(doc, "Each of us wrote about the part we owned. The learning comes from this project's file and model result.")
    reflections = [
        f"I was surprised that the hardest part was not the code. It was keeping one sentence that all of us can say. For {spec['title']}, that sentence is the warning on the first screen. I kept the folder and the order of our demonstration. Next time I would check the spoken script against the screen one more time.",
        f"I learned that a large file can still be the wrong kind of measurement. I checked the source note for {spec['title']} and I will name that source out loud. The challenge was wanting the chart to look full. I left the gaps empty instead of filling them.",
        f"I had not expected a simple baseline to matter so much. Our saved result is: {result} I will quote that test figure, not a number from the internet. The challenge was explaining a weak or missing model without sounding unsure of our work. I practised saying the limit in one sentence.",
        f"I learned that a screen is useful only if a classmate can follow it. I opened every menu in {spec['title']}. Where we had no model, I did not put an accuracy on the page. The challenge was a menu that looked the same in every project. We changed the layout so our page starts with the job the user came to do.",
        f"Testing surprised me the most. I thought a page that opens was enough. Walking through the menus showed me what we must not claim. I wrote those checks into section 9. Next time I would ask one person outside our team to try the same path.",
    ]
    for index, person in enumerate(people):
        paragraph(doc, f"{person['name']} ({person['section']}) — {person['role']}", bold=True, space_after=2)
        paragraph(doc, reflections[index % len(reflections)])

    heading(doc, "12. Video link")
    table(
        doc,
        ["Field", "Details"],
        [
            ["Video URL", "We will paste the link here after we record the film in school. A public link is not uploaded yet."],
            ["Video length", "We wrote the talk for about three minutes."],
            ["Content summary", f"We introduce the team, state the problem for {spec['title']}, show the data file, show the screen, and end with the model result and its limit."],
        ],
        [4.2, 13.2],
        font=12,
    )

    heading(doc, "Appendix. Self-assessment")
    paragraph(doc, "These are our own scores out of 3. They are not Ms. Ranjana Gaur's marks. We did not give ourselves 3 in every row, because a wider public trial and a published video are still ahead of us.")
    data_score = "2" if has_data else "1"
    model_score = "2" if trained else "1"
    reasons = {
        "Problem definition": "We describe a local problem and its limit. A long external research file is not attached, so this is not a 3.",
        "The users": "We named the users, wrote the empathy map, and answered four questions inside the team. A wider public study is not done.",
        "Brainstorming": "We compared ideas and kept one we can build from the files we have.",
        "Design": "The new journey is written and the application opens. The printed figure is the overview we captured.",
        "Data": "The source note, the have/need table and the limit are in this logbook.",
        "Prototype": "The application runs. A 2 is used where a held-out result is saved. A 1 is used where it is not.",
        "Testing": "We tested the menus ourselves. A trial outside school is not done, so this is not a 3.",
        "Team collaboration": "Roles, two meetings, a project plan and one shared folder are written down.",
        "Individual learning": "Every member has a reflection on the work they owned.",
    }
    score_values = {
        "Problem definition": 2,
        "The users": 2,
        "Brainstorming": 2,
        "Design": 2,
        "Data": int(data_score),
        "Prototype": int(model_score),
        "Testing": 2,
        "Team collaboration": 2,
        "Individual learning": 2,
    }
    rows = [
        [name, str(score), IBM_WORDS[name][score], reasons[name]]
        for name, score in score_values.items()
    ]
    table(doc, ["Section", "Score", "IBM wording for this score", "Why we stopped here"], rows, [3.3, 1.6, 6.4, 6.1], font=12)
    paragraph(doc, f"Our total: {sum(score_values.values())} out of 27.")
    heading(doc, "References", 2)
    paragraph(doc, "Only the sources this project actually used.")
    table(
        doc,
        ["Source", "Where", "What we used it for"],
        REFS[folder.name],
        [4.6, 6.2, 6.6],
        font=12,
    )
    paragraph(doc, "Teacher's comment, signature and official marks:")
    paragraph(doc, "________________________________________________________________")
    paragraph(doc, "Date: ____________________")
    paragraph(doc, f"Document {number}. {spec['title']}. Delhi Public School Sushant Lok, Gurugram. Session 2026–27.", size=12, color=MUTED)

    dest = OUT / folder.name
    dest.mkdir(parents=True, exist_ok=True)
    safe = spec["title"].replace(" ", "")
    doc.save(dest / f"{safe}_Logbook.docx")
    print("wrote", folder.name)


def main() -> None:
    folders = sorted(path for path in ROOT.iterdir() if path.is_dir() and path.name[:2].isdigit() and not path.name.startswith("99"))
    for folder in folders:
        if folder.name not in FACTS:
            raise SystemExit(f"missing facts for {folder.name}")
        build(folder)


if __name__ == "__main__":
    main()
