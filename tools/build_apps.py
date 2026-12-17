"""Write the 18 independent Streamlit applications. Data files are not invented here."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KIT = Path(__file__).with_name("templates") / "kit.py"

PAGE = '''import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[{parents}]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.kit import run
from src.spec import SPEC

run(SPEC, {page!r})
'''

REQUIREMENTS = """streamlit>=1.32
pandas>=2.0
numpy>=1.24
scikit-learn>=1.3
plotly>=5.18
matplotlib>=3.7
opencv-python>=4.8
folium>=0.15
streamlit-folium>=0.18
python-docx>=1.1
openpyxl>=3.1
joblib>=1.3
requests>=2.31
pillow>=10.0
reportlab>=4.0
"""


def about(sections: list[tuple[str, str]]) -> list[dict]:
    return [{"heading": heading, "body": body} for heading, body in sections]


def colors(base: str, bg: str, panel: str, ink: str, muted: str, accent: str, on: str, warn: str, line: str) -> dict:
    return {
        "base": base,
        "bg": bg,
        "panel": panel,
        "ink": ink,
        "muted": muted,
        "accent": accent,
        "on_accent": on,
        "warn": warn,
        "line": line,
    }


SPECS = [
    {
        "folder": "01_AirScope",
        "title": "AirScope",
        "mark": "AS",
        "icon": "◌",
        "kicker": "Environmental intelligence",
        "tagline": "Indicative air quality for Gurugram sampling zones, from a public atmospheric model.",
        "colors": colors("dark", "#07111f", "#10243a", "#e7f0ef", "#9eb0c3", "#1fa97a", "#042016", "#e0a100", "#1d3b52"),
        "banner": "These concentrations come from the Open-Meteo Air Quality API (CAMS), not from CPCB station monitors. Several zones can share one model cell.",
        "primary_file": "data/processed/daily_air_quality.csv",
        "date_col": "date",
        "zone_col": "zone",
        "lat_col": "latitude",
        "lon_col": "longitude",
        "map_value": "pm2_5",
        "popup_cols": ["zone", "date", "pm2_5", "pm10", "indicative_aqi", "aqi_category"],
        "search_cols": ["zone", "aqi_category", "dominant_pollutant"],
        "insight_kind": "air",
        "model_file": "models/pm25_next_day.joblib",
        "predict_title": "Next-day PM2.5",
        "predict_label": "Predicted next-day PM2.5 (µg/m³)",
        "kpi_measures": [["pm2_5", "Mean PM2.5", 1], ["pm10", "Mean PM10", 1], ["indicative_aqi", "Mean indicative AQI", 0]],
        "charts": [
            {"type": "line", "x": "date", "y": "pm2_5", "color": "zone", "title": "Daily mean PM2.5 by sampling zone"},
            {"type": "bar_mean", "x": "zone", "y": "pm2_5", "title": "Mean PM2.5 in the current filter"},
            {"type": "scatter", "x": "relative_humidity_2m_mean", "y": "pm2_5", "color": "zone", "title": "PM2.5 and relative humidity"},
            {"type": "bar_count", "x": "aqi_category", "y": "pm2_5", "title": "Days by indicative AQI category"},
        ],
        "footnote": "Health bands follow CPCB category names. Good: little expected impact. Satisfactory: sensitive people may feel mild discomfort. Moderate: people with asthma, lung disease or heart disease may feel breathing discomfort. Poor: longer exposure may discomfort most people. Very Poor: longer exposure may lead to respiratory illness. Severe: healthy people may be affected, and people who are already ill may be seriously affected. This is a paraphrase of public CPCB guidance, not a medical diagnosis. The indicative index uses daily means. CPCB's published method uses specific averaging periods, at least 16 hours, and at least three pollutants including PM.",
        "home": "overview",
        "pages": ["01_Explorer", "02_Map", "03_Predict", "04_Data_Quality", "05_Model", "06_Report", "07_About"],
        "page_ids": ["explorer", "map", "predict", "quality", "model", "report", "about"],
        "students": ["Aditya Singh — XII C", "Vibhor Shukla — XII B", "Kanav Chhabra — XII C", "Chetan Tiwari — XII B", "Aarush Pandey — XII A"],
        "empty_message": "Daily air-quality file not found. Run the data build before opening the dashboard.",
        "quality_note": "A day is given an indicative AQI only when at least 16 hourly values and three pollutants, including PM2.5 or PM10, are present. US AQI from the API is stored as us_aqi_mean and is not shown as the Indian index.",
        "about": about([
            ("Problem", "Gurugram residents and students hear a single AQI number, but it is hard to see how particulate pollution and weather moved together over several years, or whether a city-wide model can tell sectors apart."),
            ("What this application uses", "Hourly CAMS fields for PM2.5, PM10, nitrogen dioxide, sulphur dioxide, carbon monoxide and ozone were requested from the Open-Meteo Air Quality API for 12 geocoded sampling zones, then averaged to days. Weather comes from the Open-Meteo historical weather archive. Coordinates were returned by Nominatim and checked against a Haryana bounding box."),
            ("Model", "The model predicts the next day's mean PM2.5 from the current day's pollutants and weather. Training, validation and test periods are consecutive blocks of dates. A historical-mean baseline is reported beside the selected model. The PM2.5 sub-index is a CPCB formula applied to a prediction; it is not a full official AQI."),
            ("What it does not do", "It does not read CPCB or HSPCB monitors. OpenAQ and data.gov.in were not used because they required an API key. Equal values in neighbouring zones must not be described as independent station readings."),
        ]),
    },
    {
        "folder": "02_TrafficPulse",
        "title": "TrafficPulse",
        "mark": "TP",
        "icon": "▣",
        "kicker": "Road inventory",
        "tagline": "Major OpenStreetMap roads in Gurugram. Vehicle counts are entered by students, not estimated.",
        "colors": colors("dark", "#121417", "#1c2430", "#e8eef8", "#a9b6c9", "#3d8bfd", "#041225", "#f5c400", "#2a3544"),
        "banner": "No GMDA, ITMS or CCTV feed is connected. Congestion is not estimated from the road map.",
        "primary_file": "data/processed/major_roads.csv",
        "zone_col": "zone",
        "lat_col": "latitude",
        "lon_col": "longitude",
        "popup_cols": ["name", "highway", "lanes", "maxspeed", "zone"],
        "search_cols": ["name", "highway", "zone"],
        "insight_kind": "roads",
        "kpi_measures": [],
        "charts": [
            {"type": "bar_count", "x": "highway", "y": "latitude", "title": "Major road ways by highway class"},
            {"type": "bar_count", "x": "zone", "y": "latitude", "title": "Major road ways by nearest sampling zone"},
        ],
        "home": "overview",
        "pages": ["01_Map", "02_Explorer", "03_Observations", "04_Data_Quality", "05_Model", "06_About"],
        "page_ids": ["map", "explorer", "collect", "quality", "model", "about"],
        "no_model_message": "A traffic-volume model was not trained. The OpenStreetMap extract has road class, names and centre points, not vehicle counts. Save counts with the observation form, then train only on those rows.",
        "form_fields": [
            {"name": "date", "label": "Date", "kind": "date"},
            {"name": "time", "label": "Time (for example 08:15)", "kind": "text"},
            {"name": "location_name", "label": "Place observed", "kind": "text"},
            {"name": "zone", "label": "Sampling zone", "kind": "text"},
            {"name": "latitude", "label": "Latitude, if you verified it", "kind": "text"},
            {"name": "longitude", "label": "Longitude, if you verified it", "kind": "text"},
            {"name": "vehicle_count", "label": "Vehicles counted in the interval", "kind": "number"},
            {"name": "vehicle_category", "label": "Main vehicle category you counted", "kind": "select", "options": ["mixed", "two wheeler", "car", "bus", "truck", "three wheeler"]},
            {"name": "notes", "label": "Interval length and method", "kind": "text"},
        ],
        "collect_help": "Count vehicles for a stated interval and write that interval in the notes. Do not copy a number from a map.",
        "students": ["Ashman — XII C", "Rishabh Ranjan — XII C", "Kush Kaushik — XII C"],
        "empty_message": "Major-road file not found.",
        "quality_note": "Each row is one OpenStreetMap way of motorway, trunk, primary, secondary or tertiary class, represented by its centre point. It is not a traffic count.",
        "about": about([
            ("Problem", "Students can see queues at Sohna Road, Golf Course Road or Manesar, but a school project cannot claim access to restricted traffic cameras."),
            ("What this application uses", "OpenStreetMap ways in those highway classes were downloaded through the Overpass API. Each way is stored once, with its name, class, lanes and maxspeed where the map has those tags, and the centre coordinate returned by Overpass."),
            ("Counts", "The observation form stores a count only after someone enters it. Until that file has real rows, TrafficPulse is a road inventory and a data-collection tool."),
            ("Ethics", "Do not photograph number plates or people. Do not describe this map as live traffic."),
        ]),
    },
    {
        "folder": "03_TransitWise",
        "title": "TransitWise",
        "mark": "TW",
        "icon": "◍",
        "kicker": "Public transport supply",
        "tagline": "Gurugram Metropolitan City Bus routes and stops from a community GTFS build.",
        "colors": colors("light", "#f4f8fb", "#ffffff", "#102a43", "#627d98", "#0f766e", "#f0fdfa", "#b45309", "#d9e2ec"),
        "banner": "Scheduled trips are not passenger counts. The GTFS file is an unofficial reconstruction from Chalo's public scheduler, packaged by reclaim.city. It is not an official GMCBL open-data release.",
        "primary_file": "data/processed/stops.csv",
        "zone_col": "zone",
        "lat_col": "latitude",
        "lon_col": "longitude",
        "map_value": "trips",
        "popup_cols": ["stop_name", "trips", "routes_serving", "zone"],
        "search_cols": ["stop_name", "zone"],
        "insight_kind": "transit",
        "model_file": "models/stop_service.joblib",
        "predict_title": "Scheduled service at a location",
        "predict_label": "Estimated scheduled trips",
        "kpi_measures": [["trips", "Mean trips per stop", 1], ["routes_serving", "Mean routes per stop", 2]],
        "charts": [
            {"type": "bar_mean", "x": "zone", "y": "trips", "title": "Mean scheduled trips by sampling zone"},
            {"type": "hist", "x": "zone", "y": "trips", "title": "Distribution of scheduled trips per stop"},
        ],
        "home": "overview",
        "pages": ["01_Map", "02_Explorer", "03_Predict", "04_Live_Status", "05_Observations", "06_Data_Quality", "07_Model", "08_About"],
        "page_ids": ["map", "explorer", "predict", "extra:live", "collect", "quality", "model", "about"],
        "extra": "transit",
        "form_fields": [
            {"name": "date", "label": "Date", "kind": "date"},
            {"name": "time", "label": "Time", "kind": "text"},
            {"name": "stop_name", "label": "Stop", "kind": "text"},
            {"name": "route_name", "label": "Route", "kind": "text"},
            {"name": "boardings_observed", "label": "People boarding during your observation", "kind": "number"},
            {"name": "alightings_observed", "label": "People alighting", "kind": "number"},
            {"name": "notes", "label": "How long you watched", "kind": "text"},
        ],
        "students": ["Rohan Makarwa — XII C", "Aksharan Vibgyor — XII C", "Aaradhya Dabas — XII C", "Daksh Puri — XII C"],
        "empty_message": "GTFS stop file not found.",
        "quality_note": "Trip totals count distinct trip_id values in stop_times joined to trips. Times between stops in the source feed are interpolated. Do not treat them as surveyed running times.",
        "about": about([
            ("Problem", "A city bus network can look dense on one corridor and thin on another. Ridership is not published as an open stop-level table, so this project studies scheduled supply and leaves demand for a count the group actually makes."),
            ("Source", "The static feed lists Gurugram Metropolitan City Bus Ltd, with routes, stops, trips and stop times. reclaim.city built it in November 2026 from Chalo's public scheduler. The licence field in that catalogue is empty. Use it for study, with attribution, and do not present it as a GMDA product."),
            ("Model", "A regression model estimates scheduled trips from latitude, longitude and sampling zone. Entire zones were held out for testing. A poor geographic score means the timetable is not a smooth function of location. It still does not estimate how many people board."),
            ("Live data", "A status document from the community realtime mirror may load on the Live Status page. If it does not, the page says that live data is unavailable and the map remains the static timetable."),
        ]),
    },
    {
        "folder": "04_RoadCare_AI",
        "title": "RoadCare AI",
        "mark": "RC",
        "icon": "◆",
        "kicker": "Road image measurements",
        "tagline": "Measure a road photograph. Defect labels are saved only when the group assigns them.",
        "colors": colors("dark", "#1a1c1f", "#2a241c", "#f6f1e7", "#c8bba6", "#f97316", "#1a0d04", "#facc15", "#3f382e"),
        "banner": "Sharpness and edge measurements are not a pothole detector. No labeled road-image set was available to train one.",
        "primary_file": "data/collected/observations.csv",
        "date_col": "date",
        "zone_col": "zone",
        "lat_col": "latitude",
        "lon_col": "longitude",
        "search_cols": ["location_name", "defect_type", "zone"],
        "insight_kind": "collected",
        "kpi_measures": [],
        "charts": [{"type": "bar_count", "x": "defect_type", "y": "latitude", "title": "Saved records by defect label"}],
        "home": "lab",
        "pages": ["01_Observations", "02_Map", "03_Model", "04_About"],
        "page_ids": ["collect", "map", "model", "about"],
        "extra": "vision",
        "vision_warning": "This laboratory measures blur, edges and colour. It does not draw a box around a pothole and it does not assign severity unless you type a label yourself.",
        "no_model_message": "No road-damage model is saved. Public datasets such as RDD are large and were not downloaded into this project. Train only after the group has labeled its own photographs.",
        "form_fields": [
            {"name": "date", "label": "Date", "kind": "date"},
            {"name": "location_name", "label": "Road or junction", "kind": "text"},
            {"name": "zone", "label": "Sampling zone", "kind": "text"},
            {"name": "latitude", "label": "Latitude, if verified", "kind": "text"},
            {"name": "longitude", "label": "Longitude, if verified", "kind": "text"},
            {"name": "defect_type", "label": "What you saw", "kind": "select", "options": ["pothole", "crack", "broken edge", "patch", "no defect visible", "not sure"]},
            {"name": "severity", "label": "Your severity note", "kind": "select", "options": ["not graded", "low", "moderate", "high"]},
            {"name": "image_file", "label": "Image file name", "kind": "text"},
            {"name": "notes", "label": "Notes", "kind": "text"},
        ],
        "students": ["Neev Saini — XII C", "Ayesha Malik — XII C", "Kunsh Kapoor — XII C", "Anish Agarwal — XII C", "Saarthak Magoo — XII C"],
        "empty_message": "No road observations have been saved yet. Use the laboratory and the observation form.",
        "quality_note": "Saved rows are student observations. They are not a city-wide road audit.",
        "about": about([
            ("Problem", "Potholes and broken edges are a daily complaint in Gurugram, but an honest school model needs photographs that the group has labeled."),
            ("What the laboratory does", "An uploaded image is decoded with OpenCV. The page reports Laplacian variance (a sharpness measure), the share of Canny edge pixels, and the mean colour. Those numbers describe the file."),
            ("What it does not do", "It does not claim a detection accuracy. A labeled training folder was not assembled from a dataset whose licence and contents had been inspected image by image."),
            ("Next collection", "Photograph the road surface, not people or plates. Record the place only with coordinates you have checked. Keep the label you assign separate from any future model score."),
        ]),
    },
    {
        "folder": "05_RainRoute",
        "title": "RainRoute",
        "mark": "RR",
        "icon": "◎",
        "kicker": "Rainfall intelligence",
        "tagline": "Daily rainfall for Gurugram sampling zones, with IMD rainfall bands. Waterlogging is recorded only by observation.",
        "colors": colors("dark", "#061525", "#0c2944", "#e6f4ff", "#9ec5e8", "#22d3ee", "#042028", "#38bdf8", "#164e73"),
        "banner": "Rainfall is reanalysis from the Open-Meteo historical weather API, not an IMD station extract. Waterlogging incidents are not in this file.",
        "primary_file": "data/processed/daily_rainfall.csv",
        "date_col": "date",
        "zone_col": "zone",
        "lat_col": "latitude",
        "lon_col": "longitude",
        "map_value": "precipitation_sum",
        "popup_cols": ["zone", "date", "precipitation_sum", "imd_category"],
        "search_cols": ["zone", "imd_category"],
        "insight_kind": "rain",
        "model_file": "models/next_day_rain.joblib",
        "predict_title": "Next-day rainfall amount",
        "predict_label": "Predicted precipitation (mm)",
        "kpi_measures": [["precipitation_sum", "Mean daily precipitation (mm)", 2], ["rain_sum", "Mean daily rain (mm)", 2]],
        "charts": [
            {"type": "line", "x": "date", "y": "precipitation_sum", "color": "zone", "title": "Daily precipitation by sampling zone"},
            {"type": "bar_count", "x": "imd_category", "y": "precipitation_sum", "title": "Zone-days by IMD rainfall band"},
            {"type": "bar_mean", "x": "zone", "y": "precipitation_sum", "title": "Mean daily precipitation by zone"},
        ],
        "home": "overview",
        "pages": ["01_Explorer", "02_Map", "03_Predict", "04_Observations", "05_Data_Quality", "06_Model", "07_About"],
        "page_ids": ["explorer", "map", "predict", "collect", "quality", "model", "about"],
        "form_fields": [
            {"name": "date", "label": "Date", "kind": "date"},
            {"name": "location_name", "label": "Place", "kind": "text"},
            {"name": "zone", "label": "Sampling zone", "kind": "text"},
            {"name": "latitude", "label": "Latitude, if verified", "kind": "text"},
            {"name": "longitude", "label": "Longitude, if verified", "kind": "text"},
            {"name": "rainfall_mm_observed", "label": "Rain gauge reading if you have one (mm)", "kind": "text"},
            {"name": "waterlogging_observed", "label": "Did you see standing water?", "kind": "select", "options": ["yes", "no", "not sure"]},
            {"name": "depth_description", "label": "Depth in your own words", "kind": "text"},
            {"name": "drainage_issue", "label": "Drainage note", "kind": "text"},
        ],
        "students": ["Kabir Pandya — XII C", "Kaushar — XII A", "Shubham — XII A", "Diya Sharma — XII A", "Alia Pandey — XII A"],
        "empty_message": "Rainfall file not found.",
        "quality_note": "IMD 24-hour bands used as a rule: no rain, very light (0.1–2.4 mm), light (2.5–15.5), moderate (15.6–64.4), heavy (64.5–115.5), very heavy (115.6–204.4), extremely heavy (204.5 mm and above). This rule is not a trained flood model.",
        "about": about([
            ("Problem", "Waterlogging in Gurugram is local. A city rainfall total does not say which underpass held water. This project keeps those two questions separate."),
            ("Rainfall data", "Daily precipitation, rain, temperature and wind were requested for each geocoded sampling zone from the Open-Meteo archive for 1 January 2023 through 20 November 2026. Spatial differences in a reanalysis can be small. Do not rank sectors as flood-prone from a millimetre of difference."),
            ("Model", "The machine-learning model predicts the next day's precipitation. It is compared with a persistence baseline that says tomorrow's rain equals today's. If persistence has the lower test error, the application says so."),
            ("Incidents", "There is no incident dot on the map until the group saves a waterlogging observation with a verified coordinate."),
        ]),
    },
    {
        "folder": "06_JalTrack",
        "title": "JalTrack",
        "mark": "JT",
        "icon": "◌",
        "kicker": "Groundwater records",
        "tagline": "CGWB groundwater levels in the Gurugram area. Municipal supply hours are a separate log.",
        "colors": colors("light", "#f3f8fc", "#ffffff", "#0b1f33", "#5c7793", "#0277bd", "#e1f5fe", "#01579b", "#d6e4f0"),
        "banner": "A groundwater level is not the number of hours water came in a sector's taps.",
        "primary_file": "data/processed/gurugram_groundwater.csv",
        "date_col": "source_date",
        "zone_col": "zone",
        "lat_col": "latitude",
        "lon_col": "longitude",
        "map_value": "water_level_m",
        "popup_cols": ["well_id", "district", "block", "water_level_m", "year", "zone"],
        "search_cols": ["well_id", "district", "block", "zone"],
        "insight_kind": "groundwater",
        "model_file": "models/groundwater_level.joblib",
        "predict_title": "Groundwater level from the previous reading",
        "predict_label": "Predicted level (source unit)",
        "kpi_measures": [["water_level_m", "Mean reported level", 2]],
        "charts": [
            {"type": "bar_mean", "x": "zone", "y": "water_level_m", "title": "Mean reported groundwater level by sampling zone"},
            {"type": "scatter", "x": "year", "y": "water_level_m", "color": "zone", "title": "Reported level by year"},
        ],
        "home": "overview",
        "pages": ["01_Map", "02_Explorer", "03_Predict", "04_Supply_Log", "05_Data_Quality", "06_Model", "07_About"],
        "page_ids": ["map", "explorer", "predict", "collect", "quality", "model", "about"],
        "form_fields": [
            {"name": "date", "label": "Date", "kind": "date"},
            {"name": "location_name", "label": "Sector or society", "kind": "text"},
            {"name": "zone", "label": "Sampling zone", "kind": "text"},
            {"name": "supply_hours", "label": "Hours of supply you recorded", "kind": "number"},
            {"name": "interruption_reported", "label": "Interruption", "kind": "select", "options": ["none observed", "low pressure", "no supply", "not sure"]},
            {"name": "notes", "label": "How you measured the hours", "kind": "text"},
        ],
        "collect_help": "Write supply hours only for a tap or tank you actually timed. This log is kept apart from the CGWB well file.",
        "students": ["Krishang Sharma — XII C", "Tanishq Kapoor — XII C", "Harshit Yadav — XII B", "Konark Sharma — XII A"],
        "empty_message": "No Gurugram-area groundwater table was produced. Check data/raw and the research log before treating any chart as city coverage.",
        "quality_note": "Wells were kept when the district name contained Gurugram or Gurgaon, or when coordinates fell inside latitude 28.20–28.56 and longitude 76.60–77.16. The level column is the numeric field identified in the CGWB file. Confirm the unit from that file before comparing wells.",
        "about": about([
            ("Problem", "Households talk about supply cuts, while government tables talk about groundwater. Mixing the two produces a confident and wrong story."),
            ("Source", "Quarterly manual groundwater files for Haryana were downloaded from the National Water Data Portal (CGWB). Rows were limited to the Gurugram area by district name or coordinate box. The original CSV is kept under data/raw."),
            ("Model", "Where there were enough dated readings, a model predicts the current level from the previous level at the same well, the year and the coordinates. The split is by time. Supply-hour prediction is not attempted from this file."),
            ("Supply log", "Hours and interruptions appear only after the group enters them."),
        ]),
    },
    {
        "folder": "07_CleanGurugram",
        "title": "CleanGurugram",
        "mark": "CG",
        "icon": "♻",
        "kicker": "Mapped waste facilities",
        "tagline": "Public bins and recycling points from OpenStreetMap, plus a log for waste you actually see.",
        "colors": colors("dark", "#121815", "#1c2820", "#e7f2ea", "#b7c9bc", "#3f8f5b", "#e8f5e9", "#d4a017", "#2c4033"),
        "banner": "A mapped bin is infrastructure. It is not a measurement of garbage on the ground.",
        "primary_file": "data/processed/waste_facilities.csv",
        "zone_col": "zone",
        "lat_col": "latitude",
        "lon_col": "longitude",
        "popup_cols": ["amenity", "name", "recycling_type", "zone"],
        "search_cols": ["amenity", "name", "zone"],
        "insight_kind": "waste",
        "kpi_measures": [],
        "charts": [
            {"type": "bar_count", "x": "amenity", "y": "latitude", "title": "Mapped facilities by type"},
            {"type": "bar_count", "x": "zone", "y": "latitude", "title": "Mapped facilities by nearest sampling zone"},
        ],
        "home": "overview",
        "pages": ["01_Map", "02_Explorer", "03_Observations", "04_Data_Quality", "05_Model", "06_About"],
        "page_ids": ["map", "explorer", "collect", "quality", "model", "about"],
        "no_model_message": "Waste volume was not modelled. OpenStreetMap does not contain how full a bin was. A classifier needs labeled photographs from the group.",
        "form_fields": [
            {"name": "date", "label": "Date", "kind": "date"},
            {"name": "location_name", "label": "Place", "kind": "text"},
            {"name": "zone", "label": "Sampling zone", "kind": "text"},
            {"name": "latitude", "label": "Latitude, if verified", "kind": "text"},
            {"name": "longitude", "label": "Longitude, if verified", "kind": "text"},
            {"name": "waste_type", "label": "What you saw", "kind": "select", "options": ["mixed litter", "household waste", "construction debris", "green waste", "drain blockage", "other"]},
            {"name": "accumulation", "label": "Accumulation in your words", "kind": "select", "options": ["small", "moderate", "large", "not sure"]},
            {"name": "collection_seen", "label": "Was collection happening?", "kind": "select", "options": ["yes", "no", "not sure"]},
            {"name": "notes", "label": "Notes", "kind": "text"},
        ],
        "students": ["Sharanya Bhatia — XII C", "Shrishti Das — XII C", "Pranjal Singh — XII C", "Nupur Tamrakar — XII C"],
        "empty_message": "Waste-facility extract not found.",
        "quality_note": "Nodes tagged amenity=waste_basket, waste_disposal or recycling inside the Gurugram bounding boxes. Absence from this extract is not absence from the street. OpenStreetMap is incomplete and is licensed under the Open Database Licence.",
        "about": about([
            ("Problem", "Waste planning needs two facts that are often confused: where a bin is supposed to be, and where waste has actually gathered."),
            ("Map", "Facility points come from OpenStreetMap via the Overpass API. The nearest sampling zone is a distance to a geocoded centre, not a ward boundary."),
            ("Observations", "Type, amount and whether a collection vehicle was seen are stored only from the form. Photographs should not include faces."),
            ("Recommendations", "The insight text names zones with fewer mapped facilities in this extract. It does not call a locality dirty."),
        ]),
    },
    {
        "folder": "08_GreenMap_AI",
        "title": "GreenMap AI",
        "mark": "GM",
        "icon": "❧",
        "kicker": "Mapped green space",
        "tagline": "Parks, grass, forest and woodland polygons from OpenStreetMap. Not a satellite NDVI product.",
        "colors": colors("light", "#f7f3ea", "#fffdf8", "#243024", "#6b705c", "#3f6b3a", "#f3f7ef", "#8c5a3c", "#e4dccb"),
        "banner": "Area is the sum of mapped polygons. It is not the percentage of Gurugram that is green, and it is not NDVI.",
        "primary_file": "data/processed/green_spaces.csv",
        "zone_col": "zone",
        "lat_col": "latitude",
        "lon_col": "longitude",
        "map_value": "area_m2",
        "popup_cols": ["name", "green_class", "area_m2", "zone"],
        "search_cols": ["name", "green_class", "zone"],
        "insight_kind": "green",
        "kpi_measures": [["area_m2", "Mean polygon area (m²)", 0]],
        "charts": [
            {"type": "bar_mean", "x": "zone", "y": "area_m2", "title": "Mean mapped polygon area by sampling zone"},
            {"type": "bar_count", "x": "green_class", "y": "area_m2", "title": "Polygons by green class"},
        ],
        "home": "overview",
        "pages": ["01_Map", "02_Explorer", "03_Observations", "04_Data_Quality", "05_Model", "06_About"],
        "page_ids": ["map", "explorer", "collect", "quality", "model", "about"],
        "no_model_message": "A predictive model of green cover was not trained. Twelve zone totals are too few for a reliable regression, and NDVI was not downloaded.",
        "form_fields": [
            {"name": "date", "label": "Date", "kind": "date"},
            {"name": "location_name", "label": "Place", "kind": "text"},
            {"name": "zone", "label": "Sampling zone", "kind": "text"},
            {"name": "latitude", "label": "Latitude, if verified", "kind": "text"},
            {"name": "longitude", "label": "Longitude, if verified", "kind": "text"},
            {"name": "vegetation_type", "label": "What you saw", "kind": "select", "options": ["trees", "shrubs", "grass", "potted plants", "bare ground", "other"]},
            {"name": "condition", "label": "Condition in your words", "kind": "select", "options": ["maintained", "dry", "overgrown", "recently planted", "not sure"]},
            {"name": "notes", "label": "Notes", "kind": "text"},
        ],
        "students": ["Jagrit Mehra — XII C", "Hardik Yadav — XII C", "Hardik Jindal — XII C", "Dhruv Yadav — XII C"],
        "empty_message": "Green-space extract not found.",
        "quality_note": "Polygon area uses a local metre approximation of the Overpass geometry. The zone is the nearest sampling centre to the polygon centroid. Parks that cross several sectors are not split.",
        "about": about([
            ("Problem", "Students need a way to compare access to green space without pretending a satellite index was computed."),
            ("Data", "Ways tagged leisure=park, leisure=garden, landuse=forest, landuse=grass or natural=wood were requested in four bounding boxes covering Gurugram, Manesar, Pataudi, Farrukhnagar and Sohna. Relations that are not ways may be missing."),
            ("NDVI", "NASA Earthdata / AppEEARS was not queried because it needs an Earthdata login. The gap is recorded rather than filled with a made-up index."),
            ("Use", "Compare mapped area and counts. Add field notes for places the map does not show. Do not publish a city green-cover percentage from this file."),
        ]),
    },
    {
        "folder": "09_ClassSense",
        "title": "ClassSense",
        "mark": "CS",
        "icon": "⌁",
        "kicker": "Reference energy series",
        "tagline": "A public house-energy dataset for method practice, and an empty slot for real classroom meters.",
        "colors": colors("light", "#f5f7ff", "#ffffff", "#1e1b4b", "#6366f1", "#4f46e5", "#eef2ff", "#7c3aed", "#e0e7ff"),
        "banner": "The charts below are the UCI Appliances Energy Prediction house in Stambruges, Belgium. They are not Delhi Public School classrooms.",
        "primary_file": "data/processed/reference_hourly_energy.csv",
        "date_col": "date",
        "search_cols": [],
        "insight_kind": "energy",
        "model_file": "models/reference_next_hour.joblib",
        "predict_title": "Next-hour appliances in the reference house",
        "predict_label": "Predicted watt-hours",
        "kpi_measures": [["Appliances", "Mean appliance Wh", 1], ["T_out", "Mean outdoor °C", 1]],
        "charts": [
            {"type": "line", "x": "date", "y": "Appliances", "title": "Reference house: hourly appliance energy"},
            {"type": "scatter", "x": "T_out", "y": "Appliances", "title": "Appliances and outdoor temperature"},
        ],
        "home": "overview",
        "pages": ["01_Explorer", "02_Predict", "03_School_Import", "04_Data_Quality", "05_Model", "06_About"],
        "page_ids": ["explorer", "predict", "extra:import", "quality", "model", "about"],
        "extra": "import_energy",
        "students": ["Aliya Trikha — XII A", "Hanshika Singh — XII A"],
        "empty_message": "Reference energy file not found. The school import page can still accept a classroom CSV.",
        "quality_note": "The UCI file was aggregated from 10-minute rows to hours. School data must not be pasted into this file. Use the School Import page.",
        "about": about([
            ("Problem", "A classroom energy project needs meter readings by room, period and occupancy. Those readings are not in any public dataset for this school."),
            ("Reference corpus", "The UCI Appliances Energy Prediction dataset records one house. It is used so the group can practise a time-based split, a mean baseline and an error metric. The model page is labeled with that geography."),
            ("School file", "Import a CSV with date, room, units_kwh and occupancy. The import page does not send those rows to the Belgian model."),
            ("Ethics", "Do not publish a cost saving for the school until the school's own meters have been summarised."),
        ]),
    },
    {
        "folder": "10_FoodWise",
        "title": "FoodWise",
        "mark": "FW",
        "icon": "◑",
        "kicker": "Canteen log",
        "tagline": "Predict food demand only after the canteen's own preparation and leftover weights are recorded.",
        "colors": colors("light", "#fff8f1", "#ffffff", "#3f2a1d", "#9a3412", "#ea580c", "#fff7ed", "#3f6212", "#fed7aa"),
        "banner": "No canteen register was found online. The dashboard stays empty until the group enters its own weights. Do not type guessed leftovers.",
        "primary_file": "data/collected/observations.csv",
        "date_col": "date",
        "search_cols": ["item", "meal"],
        "insight_kind": "collected",
        "kpi_measures": [["prepared_kg", "Mean prepared (kg)", 2], ["leftover_kg", "Mean leftover (kg)", 2]],
        "charts": [
            {"type": "line", "x": "date", "y": "leftover_kg", "color": "meal", "title": "Recorded leftovers"},
            {"type": "bar_mean", "x": "meal", "y": "leftover_kg", "title": "Mean leftover by meal"},
        ],
        "home": "overview",
        "pages": ["01_Entry", "02_Explorer", "03_Model", "04_About"],
        "page_ids": ["collect", "explorer", "model", "about"],
        "no_model_message": "A demand model was not trained. There is no public series of this canteen's portions, and synthetic plates were not created to produce an accuracy number.",
        "form_fields": [
            {"name": "date", "label": "Date", "kind": "date"},
            {"name": "meal", "label": "Meal", "kind": "select", "options": ["breakfast", "lunch", "snack", "other"]},
            {"name": "item", "label": "Item", "kind": "text"},
            {"name": "prepared_kg", "label": "Prepared (kg)", "kind": "number"},
            {"name": "served_kg", "label": "Served (kg)", "kind": "number"},
            {"name": "leftover_kg", "label": "Leftover (kg)", "kind": "number"},
            {"name": "students_present", "label": "Students counted, if known", "kind": "text"},
            {"name": "notes", "label": "Who weighed it", "kind": "text"},
        ],
        "students": ["Ananya Yadav — XII B", "Anushka Parashar — XII B", "Harshika Bansal — XII B"],
        "empty_message": "No canteen rows yet. Add a weighed record. Waste percentage can be calculated only when prepared weight is greater than zero.",
        "quality_note": "Keep one row per item per meal. Do not include student names.",
        "about": about([
            ("Problem", "Cooked food that is thrown away is both a cost and a waste of ingredients. The useful prediction is how much of a named item to prepare on a named day."),
            ("Why there is no pretrained score", "Public food-demand contests do not describe this school's menu, portion size or attendance. Using them as if they were the canteen would be misleading."),
            ("Collection", "Weigh what was prepared, what was served and what remained. Record the meal and the item. After several weeks of real rows, a time-based model can be trained and its error reported separately."),
            ("Care", "Do not shame staff or students. Report quantities, not people."),
        ]),
    },
    {
        "folder": "11_LibraryLens",
        "title": "LibraryLens",
        "mark": "LL",
        "icon": "≡",
        "kicker": "Open catalogue",
        "tagline": "Search Open Library works and see similar subjects. School copies are a separate import.",
        "colors": colors("light", "#fbf7f1", "#fffdf9", "#2a2118", "#7c5c3b", "#7f1d1d", "#f5efe6", "#a16207", "#e7d7c3"),
        "banner": "This catalogue is Open Library metadata. A book listed here is not necessarily on the school shelf.",
        "primary_file": "data/processed/catalogue.csv",
        "search_cols": ["title", "authors", "subjects", "isbn"],
        "insight_kind": "books",
        "kpi_measures": [["first_publish_year", "Mean first-publish year", 0]],
        "charts": [
            {"type": "hist", "x": "title", "y": "first_publish_year", "title": "First publication year in the current filter"},
        ],
        "home": "overview",
        "pages": ["01_Search", "02_Recommend", "03_School_Catalogue", "04_Model", "05_About"],
        "page_ids": ["explorer", "extra:recommend", "extra:school", "model", "about"],
        "extra": "library",
        "students": ["Hridya Sharma — XII B", "Nitya Agarwal — XII B", "Shivi Arora — XII B"],
        "empty_message": "Open Library extract not found.",
        "quality_note": "Works were deduplicated on the Open Library work key. Subjects are truncated to the first eight returned by the API. Cover images were not stored.",
        "about": about([
            ("Problem", "Readers find books more easily when subject, author and similar titles can be searched. The school catalogue and a public bibliography are different collections."),
            ("Data", "Eight Open Library search queries were saved: Gurugram, environment, Indian history, mathematics, computer science, public health, climate, and water conservation. The access date is in the data notes."),
            ("Recommendation", "TF-IDF vectors were fit on 80 percent of the works. Precision at 5 measures whether a recommendation shares the query work's first subject. It does not measure whether a student enjoyed the book."),
            ("School shelf", "Import accession, title, copies and copies available. Until that file is loaded, availability stays unknown."),
        ]),
    },
    {
        "folder": "12_AquaClass",
        "title": "AquaClass",
        "mark": "AC",
        "icon": "◌",
        "kicker": "School water log",
        "tagline": "Litres by block, once the school records them. No city water file is disguised as a school meter.",
        "colors": colors("light", "#f2fbfb", "#ffffff", "#083344", "#0e7490", "#0f766e", "#f0fdfa", "#155e75", "#ccfbf1"),
        "banner": "There is no downloaded school meter series. Anomaly detection runs only on rows the group enters.",
        "primary_file": "data/collected/observations.csv",
        "date_col": "date",
        "search_cols": ["block", "floor"],
        "insight_kind": "collected",
        "kpi_measures": [["litres", "Mean litres", 1]],
        "charts": [
            {"type": "line", "x": "date", "y": "litres", "color": "block", "title": "Recorded litres"},
            {"type": "bar_mean", "x": "block", "y": "litres", "title": "Mean litres by block"},
        ],
        "home": "overview",
        "pages": ["01_Entry", "02_Explorer", "03_Model", "04_About"],
        "page_ids": ["collect", "explorer", "model", "about"],
        "no_model_message": "A leakage model was not trained. Unusual use can be discussed only after the log has a baseline of real metre readings. A z-score on three invented days would not be evidence.",
        "form_fields": [
            {"name": "date", "label": "Date", "kind": "date"},
            {"name": "block", "label": "Block", "kind": "text"},
            {"name": "floor", "label": "Floor", "kind": "text"},
            {"name": "litres", "label": "Litres read from the meter or tank log", "kind": "number"},
            {"name": "student_count", "label": "Student count if it is already recorded by the school", "kind": "text"},
            {"name": "notes", "label": "Meter id or note", "kind": "text"},
        ],
        "students": ["Adit Agarwal — XII B", "Anay Jain — XII B", "Archit Jain — XII B", "Hiten Goyal — XII B"],
        "empty_message": "No school water rows yet. Enter readings from a meter book. Do not estimate litres from a monthly bill unless the bill is the source and the notes say so.",
        "quality_note": "Litres per student should be calculated only when both litres and a real student count are present.",
        "about": about([
            ("Problem", "A leak or a left-open tap is visible only against a block's own history."),
            ("Data gap", "Public groundwater tables and city supply timings do not say how many litres Block C used on a Tuesday. Those sources are used in JalTrack, not here."),
            ("Method once data exist", "Plot each block, compare weekdays, and flag a day that is far from that block's own median. Report the threshold. Do not call a single high day a confirmed leak."),
            ("Privacy", "Do not attach student names to a water row."),
        ]),
    },
    {
        "folder": "13_BinSmart",
        "title": "BinSmart",
        "mark": "BS",
        "icon": "▢",
        "kicker": "Image measurements",
        "tagline": "Inspect a waste photograph. A class is recorded only when you assign it.",
        "colors": colors("light", "#f4f7f5", "#ffffff", "#1f2933", "#3f6212", "#4d7c0f", "#f7fee7", "#365314", "#d9e7c7"),
        "banner": "No waste-image model is loaded. Colour and edge figures are not a recycling category.",
        "primary_file": "data/collected/observations.csv",
        "search_cols": ["waste_category"],
        "insight_kind": "collected",
        "kpi_measures": [],
        "charts": [{"type": "bar_count", "x": "waste_category", "y": "notes", "title": "Labels the group has saved"}],
        "home": "lab",
        "pages": ["01_Labels", "02_Model", "03_About"],
        "page_ids": ["collect", "model", "about"],
        "extra": "vision",
        "vision_warning": "Do not read the measurements as paper, plastic, metal or organic. Those classes need a labeled training set and a reported confusion matrix.",
        "no_model_message": "TrashNet and similar image collections were not downloaded as a verified, licensed training set in this build. Accuracy is therefore not stated.",
        "form_fields": [
            {"name": "image_file", "label": "File name", "kind": "text"},
            {"name": "waste_category", "label": "Category you assign", "kind": "select", "options": ["paper", "plastic", "metal", "glass", "organic", "mixed", "not sure"]},
            {"name": "notes", "label": "Where the photo was taken, without personal data", "kind": "text"},
        ],
        "students": ["Jaya Krishna Dinesh — XII B", "Kshitij Chaudhary — XII B", "Madhav Kocher — XII B"],
        "empty_message": "No labeled waste images have been saved.",
        "quality_note": "A future training folder should store images under data/raw/labeled_images/<category>/ and keep a manifest CSV. Do not mix unlabeled uploads into the accuracy calculation.",
        "about": about([
            ("Problem", "Sorting waste depends on the material, and a photograph is only a clue."),
            ("Laboratory", "OpenCV reports sharpness, edge share and mean colour so the group can show that an image was actually processed."),
            ("Training standard", "A model should be trained on labeled images, tested on images that were not in training, and shown with a confusion matrix. That standard is not met yet, so no accuracy is displayed."),
            ("Guidance", "General recycling practice still matters: keep the photograph of the object, not of a person, and follow the school's own disposal rules rather than a model that has not been trained."),
        ]),
    },
    {
        "folder": "14_PlantPal",
        "title": "PlantPal",
        "mark": "PP",
        "icon": "❀",
        "kicker": "Plant image measurements",
        "tagline": "Look at a leaf photograph with the limits of the method written on the page.",
        "colors": colors("light", "#f6f7f2", "#fffcf5", "#1f2a1f", "#4d7c0f", "#3f6212", "#f7fee7", "#854d0e", "#e4ecd4"),
        "banner": "An image measurement is not a disease diagnosis. Do not apply a chemical because of this page.",
        "primary_file": "data/collected/observations.csv",
        "search_cols": ["plant_name", "health_category"],
        "insight_kind": "collected",
        "kpi_measures": [],
        "charts": [{"type": "bar_count", "x": "health_category", "y": "notes", "title": "Labels saved by the group"}],
        "home": "lab",
        "pages": ["01_Notes", "02_Model", "03_About"],
        "page_ids": ["collect", "model", "about"],
        "extra": "vision",
        "vision_warning": "This page does not name a disease. PlantVillage-style models need their own labeled test set before a class percentage is meaningful, and even then a field photograph can fool them.",
        "no_model_message": "No plant-disease weights are saved in this project. A pretrained network was not downloaded, so none is described as fine-tuned or as trained from scratch.",
        "form_fields": [
            {"name": "image_file", "label": "File name", "kind": "text"},
            {"name": "plant_name", "label": "Plant, if you know it", "kind": "text"},
            {"name": "health_category", "label": "What you observe", "kind": "select", "options": ["looks healthy", "spots", "yellowing", "wilting", "pest damage", "not sure"]},
            {"name": "notes", "label": "Care note you want to remember", "kind": "text"},
        ],
        "students": ["Roohan Sharma — XII B", "Shreyas Kaul — XII B", "Shubh Bareja — XII B"],
        "empty_message": "No plant notes have been saved.",
        "quality_note": "Labels are the group's own words. They are not a laboratory confirmation.",
        "about": about([
            ("Problem", "Garden and school plants show spots and yellowing that students want to understand. A phone photograph does not replace a diagnosis."),
            ("What you can trust today", "The file opened, and the page can describe sharpness and colour. That shows the image pipeline works."),
            ("What you cannot trust today", "Any disease name, any spray recommendation, or any accuracy percentage. Those require a labeled dataset, a held-out test, and a clear statement of the plant species the model has seen."),
            ("Care", "If a plant is part of a study, record the species only when someone who knows it has confirmed it. Do not invent a Latin name."),
        ]),
    },
    {
        "folder": "15_DustWatch",
        "title": "DustWatch",
        "mark": "DW",
        "icon": "▫",
        "kicker": "Construction context",
        "tagline": "Mapped construction land use, kept separate from air-quality measurements.",
        "colors": colors("light", "#f6f1e8", "#fffdf8", "#3f3a34", "#78716c", "#b45309", "#fffbeb", "#44403c", "#e7dccb"),
        "banner": "DustWatch does not load PM2.5, PM10 or AQI. Construction polygons are context, not a dust reading.",
        "primary_file": "data/processed/construction_sites.csv",
        "zone_col": "zone",
        "lat_col": "latitude",
        "lon_col": "longitude",
        "popup_cols": ["name", "landuse", "construction", "zone"],
        "search_cols": ["name", "zone", "construction"],
        "insight_kind": "dust",
        "kpi_measures": [],
        "charts": [
            {"type": "bar_count", "x": "zone", "y": "latitude", "title": "Mapped construction features by sampling zone"},
        ],
        "home": "overview",
        "pages": ["01_Map", "02_Observations", "03_Data_Quality", "04_Model", "05_About"],
        "page_ids": ["map", "collect", "quality", "model", "about"],
        "no_model_message": "Visible dust severity was not predicted. There is no inspected dataset of Gurugram road-dust scores. AirScope's particulate model is a different project and is not reused here.",
        "form_fields": [
            {"name": "date", "label": "Date", "kind": "date"},
            {"name": "location_name", "label": "Road", "kind": "text"},
            {"name": "zone", "label": "Sampling zone", "kind": "text"},
            {"name": "latitude", "label": "Latitude, if verified", "kind": "text"},
            {"name": "longitude", "label": "Longitude, if verified", "kind": "text"},
            {"name": "dust_severity", "label": "Visible dust", "kind": "select", "options": ["low", "moderate", "high", "not sure"]},
            {"name": "road_cleanliness", "label": "Road surface", "kind": "select", "options": ["swept", "dusty", "muddy", "debris", "not sure"]},
            {"name": "construction_nearby", "label": "Construction within sight", "kind": "select", "options": ["yes", "no", "not sure"]},
            {"name": "cleaning_recorded", "label": "Cleaning seen", "kind": "select", "options": ["yes", "no", "not sure"]},
            {"name": "notes", "label": "Notes", "kind": "text"},
        ],
        "students": ["Sadhna Guha — XII D", "Harshita Sharma — XII D", "Kritika Sinha — XII D", "Sachi Manchanda — XII F"],
        "empty_message": "Construction extract not found.",
        "quality_note": "Features are OpenStreetMap ways tagged landuse=construction or with a construction key, stored as centre points. A construction site can be dusty or not. The tag does not say which.",
        "about": about([
            ("Problem", "Road dust is visible on the carriageway. Ambient PM2.5 at a model grid point is a different measurement, already studied in AirScope."),
            ("Map", "The map shows construction land use from OpenStreetMap so the group can plan where to look. It is not a dust heatmap."),
            ("Observations", "Severity, cleanliness, nearby construction and whether cleaning was seen are entered after a visit."),
            ("Limit", "Do not convert a construction count into a health warning. Health statements about particulate pollution belong with monitored concentrations, which this file does not contain."),
        ]),
    },
    {
        "folder": "16_ShopSmart",
        "title": "ShopSmart",
        "mark": "SS",
        "icon": "▤",
        "kicker": "Reference retail series",
        "tagline": "Weekly units from a public UK online retailer, and an import path for a real local shop.",
        "colors": colors("light", "#f5f3ff", "#ffffff", "#312e81", "#6d28d9", "#4c1d95", "#f5f3ff", "#7c3aed", "#ddd6fe"),
        "banner": "UCI Online Retail is a UK gift retailer from 2010–2011. It is not a shop in Gurugram. Stock alerts need a local inventory column.",
        "primary_file": "data/processed/reference_weekly_sales.csv",
        "date_col": "week",
        "insight_kind": "retail",
        "model_file": "models/reference_weekly_units.joblib",
        "predict_title": "Next-week units in the reference dataset",
        "predict_label": "Predicted units",
        "kpi_measures": [["units", "Mean weekly units", 0], ["invoices", "Mean weekly invoices", 0]],
        "charts": [
            {"type": "line", "x": "week", "y": "units", "title": "Reference dataset: units by week"},
            {"type": "scatter", "x": "invoices", "y": "units", "title": "Units and invoices"},
        ],
        "home": "overview",
        "pages": ["01_Explorer", "02_Predict", "03_Shop_Import", "04_Data_Quality", "05_Model", "06_About"],
        "page_ids": ["explorer", "predict", "extra:import", "quality", "model", "about"],
        "extra": "import_shop",
        "students": ["Akshay Chaudhary — XII E", "Atharv Verma — XII E", "Devansh Yadav — XII E"],
        "empty_message": "Reference retail file not found. Use Shop Import for a local CSV.",
        "quality_note": "Negative quantities in the source were treated as returns and removed before weekly totals. That choice changes the total and is documented.",
        "about": about([
            ("Problem", "A neighbourhood shop needs a forecast of its own products, not a national story about retail."),
            ("Reference series", "The UCI Online Retail dataset is public teaching data. Weekly units and invoice counts were aggregated. The model predicts next week's units from recent weeks. The test period is the latest part of 2010–2011."),
            ("Local file", "Import date, product, category, units_sold and stock_on_hand. Shortage alerts are calculated only from stock_on_hand in that file."),
            ("Limit", "Do not tell a Gurugram shop to order a quantity that was learned from the UK series."),
        ]),
    },
    {
        "folder": "17_ParkPulse",
        "title": "ParkPulse",
        "mark": "PK",
        "icon": "🌳",
        "kicker": "Public park directory",
        "tagline": "Named and unnamed parks and gardens from OpenStreetMap. Visitor numbers start at zero until observed.",
        "colors": colors("light", "#f3faf4", "#ffffff", "#14532d", "#3b82f6", "#15803d", "#f0fdf4", "#1d4ed8", "#d1fae5"),
        "banner": "Facility condition and visitor counts are not in the map extract. They are entered after a visit.",
        "primary_file": "data/processed/parks.csv",
        "zone_col": "zone",
        "lat_col": "latitude",
        "lon_col": "longitude",
        "map_value": "area_m2",
        "popup_cols": ["name", "green_class", "area_m2", "zone"],
        "search_cols": ["name", "zone"],
        "insight_kind": "parks",
        "kpi_measures": [["area_m2", "Mean park polygon (m²)", 0]],
        "charts": [
            {"type": "bar_count", "x": "zone", "y": "area_m2", "title": "Park and garden polygons by sampling zone"},
            {"type": "bar_mean", "x": "zone", "y": "area_m2", "title": "Mean polygon area by zone"},
        ],
        "home": "overview",
        "pages": ["01_Map", "02_Directory", "03_Visits", "04_Data_Quality", "05_Model", "06_About"],
        "page_ids": ["map", "explorer", "collect", "quality", "model", "about"],
        "no_model_message": "Usage was not predicted. A model of morning versus evening crowds needs the visit log. Clustering parks by area would only restate the area column.",
        "form_fields": [
            {"name": "date", "label": "Date", "kind": "date"},
            {"name": "time_of_day", "label": "Time of day", "kind": "select", "options": ["morning", "afternoon", "evening"]},
            {"name": "park_name", "label": "Park", "kind": "text"},
            {"name": "weekday_or_weekend", "label": "Day type", "kind": "select", "options": ["weekday", "weekend"]},
            {"name": "visitor_count", "label": "People you counted", "kind": "number"},
            {"name": "facility_note", "label": "Facilities you checked", "kind": "text"},
            {"name": "maintenance_note", "label": "Maintenance note", "kind": "text"},
        ],
        "collect_help": "Count people present during a short stated visit. Do not invent a daily footfall.",
        "students": ["Tvisha Kalra — XII E", "Bhavya Chauhan — XII E", "Advay Agha — XII E", "Mahi — XII A", "Vivek — XII A"],
        "empty_message": "Park extract not found.",
        "quality_note": "Rows are leisure=park or leisure=garden polygons from the green-space extract. A garden inside a campus may be included because the map says so. Check the name before calling it a public park.",
        "about": about([
            ("Problem", "Gurugram's parks differ in size, access and upkeep. A directory is useful only if it does not invent how many people came."),
            ("Directory", "Polygons tagged as park or garden were taken from the OpenStreetMap green extract. Area is computed from the polygon. The sampling zone is the nearest geocoded centre."),
            ("Visits", "Morning, evening, weekday and weekend comparisons appear after visits are saved. Until then the comparison is not shown."),
            ("Access", "A park on the map may still be hard to enter. Access notes belong in the visit form, not in a guessed score."),
        ]),
    },
    {
        "folder": "18_CivicVoice",
        "title": "CivicVoice",
        "mark": "CV",
        "icon": "✎",
        "kicker": "Local complaint log",
        "tagline": "Classify a complaint with visible keywords. Nothing is sent to an authority.",
        "colors": colors("light", "#f4f7fb", "#ffffff", "#0f172a", "#0369a1", "#0f2744", "#e0f2fe", "#ea580c", "#dbe4ee"),
        "banner": "Saving a complaint here does not file it with MCG, GMDA or any government portal.",
        "primary_file": "data/collected/observations.csv",
        "date_col": "date",
        "zone_col": "zone",
        "lat_col": "latitude",
        "lon_col": "longitude",
        "search_cols": ["locality", "category", "complaint_text"],
        "insight_kind": "collected",
        "kpi_measures": [],
        "charts": [{"type": "bar_count", "x": "category", "y": "locality", "title": "Saved complaints by the category you selected"}],
        "home": "collect",
        "pages": ["01_Keyword_Check", "02_Records", "03_Map", "04_Model", "05_About"],
        "page_ids": ["extra:keywords", "explorer", "map", "model", "about"],
        "extra": "civic",
        "no_model_message": "A text model was not trained. No public, licence-clear corpus of Gurugram complaint sentences was available. The keyword check is a transparent baseline: it lists the words that matched. It is not a measured accuracy.",
        "form_fields": [
            {"name": "date", "label": "Date", "kind": "date"},
            {"name": "locality", "label": "Locality", "kind": "text"},
            {"name": "zone", "label": "Sampling zone", "kind": "text"},
            {"name": "latitude", "label": "Latitude, if verified", "kind": "text"},
            {"name": "longitude", "label": "Longitude, if verified", "kind": "text"},
            {"name": "category", "label": "Category you choose", "kind": "select", "options": ["waste", "water", "road", "drainage", "streetlight", "park", "other"]},
            {"name": "complaint_text", "label": "What happened, without names or phone numbers", "kind": "text"},
            {"name": "status", "label": "Status in this school log", "kind": "select", "options": ["noted", "being discussed", "closed in this log"]},
        ],
        "collect_help": "This log is for the project. It does not notify the municipal corporation.",
        "students": ["Aditya Thakur — XII F", "Pranav Chopra — XII F", "Pratham Dahiya — XII F"],
        "empty_message": "No complaints have been entered.",
        "quality_note": "The map plots only rows with coordinates the writer supplied. A locality name alone is not given a guessed pin.",
        "about": about([
            ("Problem", "Civic complaints repeat. A school can study the wording and the categories it collects. It cannot claim that a municipality received them."),
            ("Keyword baseline", "The checker looks for a small listed vocabulary for waste, water, roads, drainage, lights and parks, and it shows the matching words. If nothing matches, the text stays unclassified. There is no accuracy figure because the sentences were not a labeled test set."),
            ("A future model", "When the group has at least a few dozen of its own labeled sentences, TF-IDF with Naive Bayes can be trained and tested on held-out sentences from that same log. Until then the model page stays empty of scores."),
            ("Privacy", "Do not store names, phone numbers or photographs of residents."),
        ]),
    },
]


EXTRAS = {}


def _vision(warning: str) -> str:
    return f'''
import numpy as np
import streamlit as st

WARNING = {warning!r}

def lab():
    st.warning(WARNING)
    upload = st.file_uploader("Photograph", type=["jpg", "jpeg", "png", "webp"])
    if upload is None:
        st.info("Upload a photograph to measure it. No class will be assigned automatically.")
        return
    import cv2
    raw = np.frombuffer(upload.getvalue(), dtype=np.uint8)
    image = cv2.imdecode(raw, cv2.IMREAD_COLOR)
    if image is None:
        st.error("That file could not be read as an image.")
        return
    st.image(cv2.cvtColor(image, cv2.COLOR_BGR2RGB), use_container_width=True)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    sharpness = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    edges = cv2.Canny(gray, 80, 160)
    edge_share = float((edges > 0).mean())
    mean_bgr = image.mean(axis=(0, 1))
    left, mid, right = st.columns(3)
    left.metric("Sharpness", f"{{sharpness:.1f}}")
    mid.metric("Edge share", f"{{edge_share:.3f}}")
    right.metric("Mean green channel", f"{{mean_bgr[1]:.1f}}")
    st.caption("Sharpness is the variance of the Laplacian. Edge share is the fraction of pixels marked by a Canny edge detector. Neither number is a class label.")

def attach(spec):
    spec["lab_fn"] = lab
'''


EXTRAS["vision"] = None  # filled per project because the warning differs

EXTRAS["transit"] = '''
import requests
import streamlit as st

def live(_frame):
    st.subheader("Feed status")
    url = "https://maps.reclaim.city/gurugram/rt/status.json"
    try:
        response = requests.get(url, timeout=8, headers={"User-Agent": "DPS-SushantLok-educational"})
        response.raise_for_status()
        st.json(response.json())
        st.caption("This status document comes from the reclaim.city community mirror of a Gurugram bus feed. It is not an official GMCBL system. Vehicle positions are published as protobuf and are not drawn on this page.")
    except Exception:
        st.warning("Live data unavailable — displaying the latest available historical or collected observations.")

def attach(spec):
    spec.setdefault("extra_pages", {})["live"] = live
'''

EXTRAS["library"] = '''
import json
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st
from sklearn.metrics.pairwise import cosine_similarity

from src.kit import ROOT

def recommend(_frame):
    st.subheader("Similar works in the training catalogue")
    model_path = ROOT / "models" / "recommender.joblib"
    metrics_path = ROOT / "models" / "metrics.json"
    if not model_path.exists():
        st.info("The recommender file is not in models/ yet.")
        return
    bundle = joblib.load(model_path)
    vector = bundle["vectorizer"]
    train = bundle["train_index"].fillna("")
    query = st.text_input("Describe a book or paste a title")
    if not query:
        st.caption("Recommendations are drawn from the works the vectoriser was fit on. Held-out works were used only to compute precision at 5.")
        return
    matrix = vector.transform((train["title"] + " " + train["subjects"]).str.lower())
    scores = cosine_similarity(vector.transform([query.lower()]), matrix).ravel()
    order = scores.argsort()[::-1][:5]
    rows = train.iloc[order].copy()
    rows.insert(0, "similarity", scores[order].round(3))
    st.dataframe(rows, use_container_width=True, hide_index=True)
    if metrics_path.exists():
        metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
        precision = metrics.get("precision_at_5_same_first_subject")
        if precision is not None:
            st.caption(f"On {metrics.get('queries_scored')} held-out works, precision at 5 for a shared first subject was {precision:.3f}. That is not a reader-satisfaction score. School availability is not shown here.")

def school(_frame):
    st.subheader("School catalogue import")
    st.markdown("Columns expected: accession_number, title, authors, subjects, isbn, copies, copies_available.")
    upload = st.file_uploader("School CSV", type=["csv"])
    if upload is None:
        st.info("No school file is loaded. Open Library titles above are not marked as available.")
        return
    frame = pd.read_csv(upload)
    st.dataframe(frame.head(200), use_container_width=True, hide_index=True)
    st.caption("This table is the uploaded file only. It is not written into the Open Library extract.")

def attach(spec):
    spec.setdefault("extra_pages", {})["recommend"] = recommend
    spec["extra_pages"]["school"] = school
'''

EXTRAS["civic"] = '''
import streamlit as st

RULES = [
    ("waste", ["garbage", "trash", "dump", "waste", "litter", "bin", "kachra"]),
    ("water", ["water", "supply", "tap", "pipeline", "sewage", "tanker"]),
    ("road", ["pothole", "road", "street", "footpath", "signal"]),
    ("drainage", ["drain", "waterlogging", "flood", "gutter", "rainwater"]),
    ("streetlight", ["light", "streetlight", "dark", "lamp"]),
    ("park", ["park", "garden", "playground", "tree"]),
]

def keywords(_frame):
    st.subheader("Keyword baseline")
    st.caption("The category below is the listed vocabulary with the most matches. Matching words are shown. This is not a trained classifier and it has no accuracy score.")
    text = st.text_area("Complaint text")
    if not text:
        return
    found = []
    lowered = text.lower()
    for category, words in RULES:
        hits = [word for word in words if word in lowered]
        if hits:
            found.append((category, hits))
    if not found:
        st.info("No listed keyword matched. Leave this unclassified rather than forcing a category.")
        return
    found.sort(key=lambda item: len(item[1]), reverse=True)
    st.metric("Suggested category", found[0][0])
    st.write({"matches": {name: words for name, words in found}})

def attach(spec):
    spec.setdefault("extra_pages", {})["keywords"] = keywords
'''

EXTRAS["import_energy"] = '''
import pandas as pd
import streamlit as st

def importer(_frame):
    st.subheader("School meter import")
    st.markdown("Expected columns include date, room and units_kwh. Rows stay in this page. They are not scored with the Belgian reference model.")
    upload = st.file_uploader("Classroom CSV", type=["csv"])
    if upload is None:
        st.info("No school file loaded.")
        return
    frame = pd.read_csv(upload)
    st.dataframe(frame.head(200), use_container_width=True, hide_index=True)
    if "units_kwh" in frame.columns:
        st.metric("Mean units_kwh in the upload", f"{pd.to_numeric(frame['units_kwh'], errors='coerce').mean():.3f}")
    st.caption("Train a school model only after the file has a date order and enough rows to hold out a final period. That training is intentionally not automatic on a small upload.")

def attach(spec):
    spec.setdefault("extra_pages", {})["import"] = importer
'''

EXTRAS["import_shop"] = '''
import pandas as pd
import streamlit as st

def importer(_frame):
    st.subheader("Local shop import")
    st.markdown("Expected columns: date, product, category, units_sold, stock_on_hand. The UK reference model is not applied to this file.")
    upload = st.file_uploader("Shop CSV", type=["csv"])
    if upload is None:
        st.info("No shop file loaded. Stock alerts stay off.")
        return
    frame = pd.read_csv(upload)
    st.dataframe(frame.head(200), use_container_width=True, hide_index=True)
    if "stock_on_hand" in frame.columns and "units_sold" in frame.columns:
        work = frame.copy()
        work["stock_on_hand"] = pd.to_numeric(work["stock_on_hand"], errors="coerce")
        work["units_sold"] = pd.to_numeric(work["units_sold"], errors="coerce")
        short = work[work["stock_on_hand"] < work["units_sold"]]
        st.metric("Rows where stock on hand is below units sold", str(len(short)))
        if len(short):
            st.dataframe(short.head(50), use_container_width=True, hide_index=True)
    else:
        st.info("Stock alerts need both stock_on_hand and units_sold.")

def attach(spec):
    spec.setdefault("extra_pages", {})["import"] = importer
'''


def write_project(spec: dict) -> None:
    folder = ROOT / spec["folder"]
    for relative in ("src", "pages", ".streamlit", "assets", "tests", "data", "documentation", "logbook", "presentation"):
        (folder / relative).mkdir(parents=True, exist_ok=True)
    shutil.copyfile(KIT, folder / "src" / "kit.py")
    (folder / "src" / "__init__.py").write_text("", encoding="utf-8")
    payload = {key: value for key, value in spec.items() if key not in {"extra", "pages", "page_ids", "home", "folder"}}
    (folder / "src" / "spec.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    extra_key = spec.get("extra")
    extra_import = ""
    if extra_key == "vision":
        (folder / "src" / "extra.py").write_text(_vision(spec["vision_warning"]), encoding="utf-8")
        extra_import = "from src import extra\nextra.attach(SPEC)\n"
    elif extra_key:
        (folder / "src" / "extra.py").write_text(EXTRAS[extra_key], encoding="utf-8")
        extra_import = "from src import extra\nextra.attach(SPEC)\n"
    (folder / "src" / "spec.py").write_text(
        "import json\nfrom pathlib import Path\nSPEC = json.loads((Path(__file__).with_name('spec.json')).read_text(encoding='utf-8'))\n" + extra_import,
        encoding="utf-8",
    )
    (folder / "app.py").write_text(PAGE.format(parents=0, page=spec["home"]).replace("parents[0]", "parents[0]"), encoding="utf-8")
    # app.py lives in the project root, so parents[0] would be wrong. Rewrite cleanly.
    (folder / "app.py").write_text(
        "import sys\nfrom pathlib import Path\nROOT = Path(__file__).resolve().parent\nif str(ROOT) not in sys.path:\n    sys.path.insert(0, str(ROOT))\nfrom src.kit import run\nfrom src.spec import SPEC\nrun(SPEC, %r)\n" % spec["home"],
        encoding="utf-8",
    )
    for filename, page_id in zip(spec["pages"], spec["page_ids"]):
        (folder / "pages" / f"{filename}.py").write_text(PAGE.format(parents=1, page=page_id), encoding="utf-8")
    palette = spec["colors"]
    (folder / ".streamlit" / "config.toml").write_text(
        "[theme]\n"
        f"base = \"{palette['base']}\"\n"
        f"primaryColor = \"{palette['accent']}\"\n"
        f"backgroundColor = \"{palette['bg']}\"\n"
        f"secondaryBackgroundColor = \"{palette['panel']}\"\n"
        f"textColor = \"{palette['ink']}\"\n"
        "font = \"sans serif\"\n",
        encoding="utf-8",
    )
    (folder / "assets" / "logo.svg").write_text(
        f'''<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64">
  <rect width="64" height="64" rx="14" fill="{palette['accent']}"/>
  <text x="32" y="40" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="20" fill="{palette['on_accent']}">{spec['mark']}</text>
</svg>
''',
        encoding="utf-8",
    )
    (folder / "requirements.txt").write_text(REQUIREMENTS, encoding="utf-8")
    students = "\n".join(f"- {name}" for name in spec["students"])
    (folder / "README.md").write_text(
        f"""# {spec['title']}

{spec['tagline']}

## Run

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Group

{students}

Mentor: Ms. Ranjana Gaur. School: Delhi Public School Sushant Lok, Gurugram. Session: 2026–27.

Suggested roles are listed in the portfolio assignment file. This repository does not claim that a student has already completed a role.

## Data rule

Charts read the CSV files in `data/`. If a file has only a header, the page says so. Sample templates in `data/sample/` are column guides, not observations.
""",
        encoding="utf-8",
    )
    (folder / "tests" / "test_data.py").write_text(
        f'''from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PRIMARY = ROOT / "{spec["primary_file"]}"

def test_primary_file_exists():
    assert PRIMARY.exists(), PRIMARY

def test_primary_is_not_secretly_synthetic():
    frame = pd.read_csv(PRIMARY)
    if "data_origin" in frame.columns and len(frame):
        assert not frame["data_origin"].astype(str).str.contains("synthetic", case=False).any()
''',
        encoding="utf-8",
    )
    (folder / "tests" / "test_model.py").write_text(
        '''import json
from pathlib import Path

def test_metrics_file_is_honest_json():
    path = Path(__file__).resolve().parents[1] / "models" / "metrics.json"
    if not path.exists():
        return
    metrics = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(metrics, dict)
    if "test_r2" in metrics:
        assert metrics["test_r2"] < 0.999
    if "precision_at_5_same_first_subject" in metrics and metrics["precision_at_5_same_first_subject"] is not None:
        assert 0 <= metrics["precision_at_5_same_first_subject"] <= 1
''',
        encoding="utf-8",
    )
    (folder / "tests" / "test_app.py").write_text(
        '''from pathlib import Path

def test_app_file_exists():
    assert (Path(__file__).resolve().parents[1] / "app.py").exists()

def test_spec_loads():
    from src.spec import SPEC
    assert SPEC["title"]
''',
        encoding="utf-8",
    )


def write_reserve() -> None:
    reserve = ROOT / "99_Reserve_Projects"
    home = reserve / "HomeEnergy_AI"
    solar = reserve / "SolarScope"
    home.mkdir(parents=True, exist_ok=True)
    solar.mkdir(parents=True, exist_ok=True)
    (home / "SPECIFICATION.md").write_text(
        """# HomeEnergy AI

Status: reserve. No student group is assigned.

## Problem

Households in Gurugram receive electricity bills but rarely see which time of day, which appliance group, or which month drives the bill. A school project can study a consented household export. It should not scrape a neighbour's meter.

## Objectives

- Import a consented CSV of date, time and units.
- Compare months and hours.
- Train a next-day energy model with a time split and a mean baseline.
- Estimate cost only with a tariff the household provides, and show the tariff on the page.

## Data

No household series was downloaded. A public building or house dataset may be used only with a banner that names the place and the licence, as ClassSense does with the UCI house. It must not be labeled as a Gurugram home.

## Method

Regression with a time-based split. Compare linear regression and a tree model against the historical mean. Do not publish an accuracy until the test period is scored.

## Application

A light indigo dashboard: import, hourly profile, monthly cost, prediction, data quality, model card. No map unless the household chooses to record a verified coordinate, which is unnecessary for a single home.

## Documentation

Same logbook and report structure as the allocated projects, written only after a household file exists.
""",
        encoding="utf-8",
    )
    (solar / "SPECIFICATION.md").write_text(
        """# SolarScope

Status: reserve. No student group is assigned.

## Problem

Residents ask whether a rooftop system would reduce their bill. A serious answer needs roof area, shade, orientation, tariff and yield data. A web form that invents savings is not that answer.

## Objectives

- Estimate annual yield from a documented solar-resource source and a roof area the user measures.
- Show the assumption for panel efficiency, performance ratio and tariff.
- Compare the estimate with a simple payback calculation the user can edit.
- State that the result is a screening estimate, not a vendor design.

## Data to seek

NASA POWER or NREL PVWatts provide solar resource. Both need their terms to be read. IMD radiation tables are another official source if a file can be downloaded. Roof polygons are not assumed from OpenStreetMap building footprints unless the footprint is inspected and the usable roof area is reduced for tanks and shade.

## Method

This is a calculation with published factors first. A machine-learning model is justified only if paired examples of predicted and measured rooftop yield exist. They do not yet.

## Application

A warm sandstone and deep-blue screening page: site inputs, monthly resource chart, editable tariff, assumption list, and a limitations panel. No student allocation.

## Documentation

Problem statement, data register, and a worked numerical example using only factors cited from the source that was actually downloaded.
""",
        encoding="utf-8",
    )


def write_root_guides() -> None:
    (ROOT / "README.md").write_text(
        """# Gurugram AI Capstone Projects 2026–27

Eighteen independent Class XII AI projects for Delhi Public School Sushant Lok, Gurugram. The reserve folder holds two unassigned specifications.

The older portfolio in this workspace was not modified.

Each numbered folder is a Streamlit application:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Data that could be downloaded from a public source is stored under that project's `data/` folder. Where a source was missing, the application asks the group to collect rows and does not fill the gap with invented city data.

Mentor: Ms. Ranjana Gaur. Session: 2026–27.

Pomila Raj (XII A) has already submitted an individual project and is not assigned here.
""",
        encoding="utf-8",
    )
    (ROOT / "MASTER_REQUIREMENTS.md").write_text(
        """# Master requirements

Academic session 2026–27. School: Delhi Public School Sushant Lok, Gurugram. Mentor: Ms. Ranjana Gaur.

## Portfolio rules

1. Eighteen groups, one project each. HomeEnergy AI and SolarScope stay unassigned.
2. Do not describe a downloaded model field, a bus timetable, or a map tag as a measurement of a different kind.
3. Do not mix student observations with public extracts without a `data_origin` value.
4. Do not quote a model score that is not in that project's `models/metrics.json`.
5. Do not send civic complaints to a government portal. The CivicVoice log is local.
6. Do not request personal phone numbers or photographs of people.
7. Coordinates are stored only when a source or a student has verified them.
8. Pomila Raj's individual submission is outside this portfolio.

## Technical stack

Python 3.11, Streamlit, pandas, scikit-learn, Plotly, Folium, OpenCV for image measurement, and ReportLab for a short PDF summary.

## Evaluation expectation

An evaluator should be able to open the app, filter the public file or see an honest empty state, read the model page, and match every score to the metrics file.
""",
        encoding="utf-8",
    )
    (ROOT / "MASTER_PROJECT_GUIDELINES.md").write_text(
        """# Project guidelines for groups

## What the mentor has prepared

A runnable application, a data folder, a model where the downloaded data could support one, and documents that describe what was and was not found.

## What the group still does

- Confirm names and suggested roles.
- Collect the rows described in `data/sample/collection_template.csv` where the project asks for local observations.
- Write the reflection sections in the logbook in your own words. Do not leave the mentor's data notes as if they were a diary of a survey you did not conduct.
- Practise the three-minute script and the viva.
- Re-train a local model only on rows you collected, and label that score separately from any reference-dataset score.

## Suggested role pattern

Use the role names in the assignment workbook as a starting point. Change them if the group agrees, and write the change in the contribution column. A role is not evidence that the work is finished.

## Demonstration

Show the data source on screen, then one filter, then one chart, then the model limitation. If the page says live data is unavailable, read that sentence. Do not imply a camera feed, a municipal complaint number, or a school meter you have not connected.

## Integrity

If a chart is empty, say that the collection has not started. An empty honest page scores more cleanly than a filled fictional one.
""",
        encoding="utf-8",
    )


def main() -> None:
    for spec in SPECS:
        write_project(spec)
        print("app", spec["folder"])
    write_reserve()
    write_root_guides()
    print("apps written", len(SPECS))


if __name__ == "__main__":
    main()
