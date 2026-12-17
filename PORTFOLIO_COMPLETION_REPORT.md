# Portfolio completion report

Delhi Public School Sushant Lok, Gurugram  
Academic session 2026–27  
Mentor: Ms. Ranjana Gaur  
Report date: 27 November 2026

This portfolio is usable for group work. It is not finished as a CBSE submission. Several projects still need measurements, photographs, or labels that only the students can collect. Three trained forecasts do not beat a simple baseline on held-out data. Those limits are written into the applications and are repeated here.

The older portfolio `CBSE_CLASS_XII_AI_CAPSTONE_2026_27` was not modified. Pomila Raj (XII A) was not given a new project.

## A. Portfolio

Parent folder:

`C:\Users\Ranjana Gaur\Downloads\final grade XII projects\GURUGRAM_AI_CAPSTONE_PROJECTS_2026_27`

- Allocated project folders: 18 (`01_AirScope` through `18_CivicVoice`).
- Reserve specifications, unallocated: 2 (`99_Reserve_Projects/HomeEnergy_AI`, `99_Reserve_Projects/SolarScope`).
- Master files present: `README.md`, `MASTER_REQUIREMENTS.md`, `MASTER_PROJECT_GUIDELINES.md`, `PROJECT_MASTER_INDEX.xlsx`, `STUDENT_GROUP_ASSIGNMENT.xlsx`, `MASTER_DATA_RESEARCH_REGISTER.xlsx`, `MASTER_DELIVERABLES_CHECKLIST.xlsx`, `MASTER_TESTING_TRACKER.xlsx`, and this report.

Each allocated folder has a Streamlit application (`app.py`), `requirements.txt`, a data folder, a logbook, a project report, a data dictionary, a source note, a presentation outline, a three-minute script, and viva questions.

## B. Student allocation

Group sizes and spellings follow the allocation list. Suggested roles are in the logbooks and in `STUDENT_GROUP_ASSIGNMENT.xlsx`. The contribution column is “To be confirmed”. Submission status is “Not submitted”, except Pomila Raj, who is recorded as already submitted and is not in any group.

| Group | Project | Students |
| --- | --- | --- |
| 1 | AirScope | Aditya Singh XII C; Vibhor Shukla XII B; Kanav Chhabra XII C; Chetan Tiwari XII B; Aarush Pandey XII A |
| 2 | TrafficPulse | Ashman XII C; Rishabh Ranjan XII C; Kush Kaushik XII C |
| 3 | TransitWise | Rohan Makarwa XII C; Aksharan Vibgyor XII C; Aaradhya Dabas XII C; Daksh Puri XII C |
| 4 | RoadCare AI | Neev Saini XII C; Ayesha Malik XII C; Kunsh Kapoor XII C; Anish Agarwal XII C; Saarthak Magoo XII C |
| 5 | RainRoute | Kabir Pandya XII C; Kaushar XII A; Shubham XII A; Diya Sharma XII A; Alia Pandey XII A |
| 6 | JalTrack | Krishang Sharma XII C; Tanishq Kapoor XII C; Harshit Yadav XII B; Konark Sharma XII A |
| 7 | CleanGurugram | Sharanya Bhatia XII C; Shrishti Das XII C; Pranjal Singh XII C; Nupur Tamrakar XII C |
| 8 | GreenMap AI | Jagrit Mehra XII C; Hardik Yadav XII C; Hardik Jindal XII C; Dhruv Yadav XII C |
| 9 | ClassSense | Aliya Trikha XII A; Hanshika Singh XII A |
| 10 | FoodWise | Ananya Yadav XII B; Anushka Parashar XII B; Harshika Bansal XII B |
| 11 | LibraryLens | Hridya Sharma XII B; Nitya Agarwal XII B; Shivi Arora XII B |
| 12 | AquaClass | Adit Agarwal XII B; Anay Jain XII B; Archit Jain XII B; Hiten Goyal XII B |
| 13 | BinSmart | Jaya Krishna Dinesh XII B; Kshitij Chaudhary XII B; Madhav Kocher XII B |
| 14 | PlantPal | Roohan Sharma XII B; Shreyas Kaul XII B; Shubh Bareja XII B |
| 15 | DustWatch | Sadhna Guha XII D; Harshita Sharma XII D; Kritika Sinha XII D; Sachi Manchanda XII F |
| 16 | ShopSmart | Akshay Chaudhary XII E; Atharv Verma XII E; Devansh Yadav XII E |
| 17 | ParkPulse | Tvisha Kalra XII E; Bhavya Chauhan XII E; Advay Agha XII E; Mahi XII A; Vivek XII A |
| 18 | CivicVoice | Aditya Thakur XII F; Pranav Chopra XII F; Pratham Dahiya XII F |

## C. Data research

Access date for the files downloaded in this build: 27 November 2026. Sampling-zone coordinates came from Nominatim and were kept only when they fell inside latitude 27.8–29.2 and longitude 76.2–77.6. Zone names are nearest sampling centres, not ward boundaries.

Downloaded and used:

| Project | What was saved | What it is |
| --- | --- | --- |
| AirScope | 16,351 daily rows, 12 zones, 1 Jan 2023 to 20 Nov 2026 | Open-Meteo Air Quality API (CAMS). Not CPCB station monitors. Several zones share one model cell. |
| RainRoute | 17,040 daily weather rows | Open-Meteo weather. Rainfall only. No waterlogging-incident register. |
| JalTrack | 1,017 CGWB rows, district name Gurugram | Groundwater level, about 5 Jan 1996 to 1 Jan 2024 in the processed file. Not municipal supply hours. |
| TransitWise | 1,117 stops, 148 routes, 3,124 trips | Unofficial Gurugram GTFS. Scheduled service, not passenger counts. Licence was not stated on the file. |
| TrafficPulse | 3,728 OpenStreetMap road centres | Map context only. Not vehicle counts and not GMDA CCTV. |
| CleanGurugram | 70 waste-amenity centres | OpenStreetMap, ODbL. Not collection tonnage. |
| GreenMap AI | 955 vegetation centres | OpenStreetMap polygon centres. Area and NDVI were not calculated. |
| ParkPulse | 618 park and garden centres | OpenStreetMap. No visitor counts. |
| DustWatch | 128 construction land-use centres | OpenStreetMap. Not PM2.5 and not shared with AirScope. |
| LibraryLens | 287 Open Library works | Catalogue metadata. Not the school shelf. Covers were not stored. |
| ClassSense | 3,290 hourly rows | UCI Appliances Energy Prediction, one house in Stambruges, Belgium. Not DPS classrooms. |
| ShopSmart | 53 weekly totals from 531,285 positive-quantity lines | UCI Online Retail, a UK online retailer, 2010–11. Not a Gurugram shop. |

Checked and not used as project data:

- OpenAQ v3 returned HTTP 401 (API key required). No key was placed in source code.
- A data.gov.in sample resource returned HTTP 400 (authorization missing).
- NASA Earthdata / NDVI was not downloaded (login required).
- GMDA CCTV and ITMS feeds were not requested.
- Live GTFS vehicle positions were not decoded. TransitWise can request a public status JSON and, if that fails, shows: “Live data unavailable — displaying the latest available historical or collected observations.”

No synthetic rows were written into the processed files. Empty collection templates are in `data/sample/collection_template.csv` and `data/collected/observations.csv` for the projects that need local observations.

## D. AI models

Algorithms compared, where a table was available: historical-mean baseline, linear regression, random forest, and gradient boosting. Seed 42. Preprocessing is inside the training pipeline. Forecasting uses a time split. TransitWise holds out whole sampling zones. LibraryLens fits TF-IDF on the training works only.

| Project | Selected method | Held-out result | Reading |
| --- | --- | --- | --- |
| AirScope | Linear regression, next-day PM2.5 | Test MAE 22.61, RMSE 32.86, R² 0.624. Baseline MAE 43.59. Train 11,653 / validation 2,343 / test 2,343. | Better than the mean on this CAMS series. Still not a CPCB forecast. |
| JalTrack | Linear regression, groundwater level | Test MAE 4.19 m, RMSE 12.09, R² 0.323. Baseline MAE 11.94. Train 652 / validation 155 / test 158. | Better than the mean on the later records. Validation R² was 0.93 and test R² was 0.32, so the validation period was easier. Do not quote the validation figure as the result. This is not a supply-hour model. |
| ClassSense | Linear regression, next-hour appliance Wh | Test MAE 35.39, R² 0.403. Baseline MAE 49.93. Train 2,302 / validation 493 / test 494. | A real result for one Belgian house. Not a classroom result. |
| LibraryLens | TF-IDF cosine similarity | Precision@5 0.259 on 54 held-out queries. Train 229 / test 58. | “Precision” means the recommendation shares the query book’s first Open Library subject. It is not a student preference score. |
| RainRoute | Random forest, next-day rainfall | Test MAE 4.46, R² −0.33. Historical-mean MAE 4.03. Persistence MAE 3.55. | The model does not beat yesterday’s rainfall or the historical mean. It is not a waterlogging model. |
| TransitWise | Gradient boosting, scheduled trips at a stop | Test MAE 48.56, R² 0.002. Baseline MAE 50.24. Train 607 / validation 172 / test 338. | Almost the same as predicting the average. Use the stop map. |
| ShopSmart | Linear regression, next-week units | Test MAE 99,197, R² −11.49. Baseline MAE 90,137. Train 35 / validation 8 / test 8. | The mean is better. Do not use it to order stock. The series is a UK reference shop, and it is short. |

No image classifier was trained. RoadCare AI, BinSmart, and PlantPal measure an uploaded photograph with OpenCV and record a class only when a student assigns one. They do not report accuracy, and they do not claim a diagnosis.

CivicVoice matches visible keywords. That is a rule, not a trained text model, and saving a complaint does not send it to MCG or GMDA.

TrafficPulse, CleanGurugram, GreenMap AI, ParkPulse, and DustWatch are geographic descriptions of the downloaded OpenStreetMap points. They do not contain a scored predictor.

FoodWise and AquaClass have working collection forms and no training rows yet.

## E. Applications

All 18 applications were started with Streamlit on 27 November 2026. Each home page was captured to `outputs/screenshots/overview.png` and embedded in that project’s `documentation/Project_Documentation.docx`. The captures show the project’s own colours, banner, and data warning. They are overview pages only. Inner pages (map, predict, model, report) were not screenshot one by one.

Pytest, run from each project folder, finished with exit code 0 and 5 passed tests (data, model, application). Those tests do not click every control. `documentation/Testing_Evidence.docx` quotes that pytest log. `MASTER_TESTING_TRACKER.xlsx` records the same passes.

Maps are included where the processed file has coordinates (air, rain, groundwater, stops, OSM points). FoodWise, ClassSense, AquaClass, LibraryLens, BinSmart, PlantPal, and ShopSmart do not pretend to map Gurugram coverage they do not have.

CSV export is available from the explorer tables. A short report page is in each app. PDF generation of the full project report is the Word file already saved under `documentation/`, not a separate in-app PDF engine.

Known limits in the running apps:

- RainRoute, TransitWise, and ShopSmart show the interpretation that the model does not beat the baseline.
- GreenMap and ParkPulse state that area was not calculated.
- DustWatch does not display AirScope pollutants.
- Vision pages refuse to invent a waste or disease class.

## F. Documentation

For every allocated project:

- `logbook/Project_Logbook.docx` — IBM–CBSE stages, school, session, mentor, and student names. Reflection lines are blank for the group to complete.
- `documentation/Project_Documentation.docx` — project-specific report, including the overview screenshot taken on 27 November 2026.
- `documentation/Testing_Evidence.docx` — pytest output and the screenshot file name.
- `data/DATA_DICTIONARY.xlsx` and `data/data_sources.md`.
- `presentation/Presentation_Outline.docx`, `Three_Minute_Video_Script.docx` (trimmed to a three-minute speaking length), and `Viva_Questions.docx`.

Student contribution tables list suggested roles. They do not claim that a student has already done the work.

## G. Pending work

Students still need to collect, and then retrain only on those labeled rows:

- TrafficPulse: counted vehicles by location, time, and category. Do not describe OSM roads as traffic volume.
- RainRoute: dated waterlogging observations with verified coordinates. Rainfall prediction should stay labeled as rainfall, and the current model should not be presented as better than persistence.
- JalTrack: supply duration and interruption logs. Groundwater can stay as a separate, sourced layer.
- CleanGurugram: waste observations and photographs. The 70 OSM amenities are not a city waste census.
- GreenMap AI: vegetation notes if the group wants more than OSM centres. Do not add an NDVI percentage unless a licensed scene is actually processed.
- ClassSense: classroom meter or equipment readings. The Belgian house model must stay labeled as a reference.
- FoodWise: canteen preparation, served quantity, and leftovers. No model exists until that file has enough rows.
- LibraryLens: the school catalogue import, if recommendations should reflect books the library holds.
- AquaClass: block-wise water readings. Do not reuse the groundwater file as school consumption.
- RoadCare AI, BinSmart, PlantPal: labeled photographs. No accuracy number should be written until a held-out confusion matrix exists.
- DustWatch: road-dust and cleaning observations. Construction points are context only.
- ShopSmart: a local shop sales and inventory CSV. The UK model must not be used to suggest a stock quantity.
- ParkPulse: visitor and facility observations. Park centres are not visitor counts.
- CivicVoice: complaints the group chooses to type in. Keyword labels are not a trained classifier and are not municipal filings.

Also still open:

- API keys, if the groups later want OpenAQ or data.gov.in. Keys belong in environment variables, not in the repository.
- Full click-through of every page, filter, map layer, and export. Overview screenshots and five pytest checks per project are the evidence that exists today.
- Inner-page screenshots, if the report should show more than the home dashboard.
- Polygon area and NDVI, which were intentionally left out because they were not computed.
- Reserve projects, which remain specifications only.

To open a project, install `requirements.txt` and run `streamlit run app.py` inside that project folder.
