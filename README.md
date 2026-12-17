# Gurugram AI Capstone Projects 2026–27

Class XII Artificial Intelligence capstone portfolio for **Delhi Public School, Sushant Lok, Gurugram**.

- **Academic session:** 2026–27  
- **Mentor:** Ms. Ranjana Gaur  
- **School:** Delhi Public School, Sushant Lok, Gurugram  

Eighteen independent Streamlit applications (`01_AirScope` through `18_CivicVoice`), plus two unassigned reserve specifications. Each numbered folder has its own `app.py`, `requirements.txt`, data, models (where trained), and supporting documentation.

## Run a project

```bash
cd 01_AirScope
pip install -r requirements.txt
streamlit run app.py
```

The same pattern works in every numbered project folder. `project_registry/projects.json` lists each app’s sidebar menus.

## Capstone Hub (one Streamlit Cloud app)

All 18 studios are available from a single entry:

```bash
pip install -r hub/requirements.txt
streamlit run hub/app.py
```

**Streamlit Community Cloud (one Create app):**

| Field | Value |
| --- | --- |
| Repository | `ranjanagaur/gurugram-ai-capstone-projects-2026-27` |
| Branch | `main` |
| Main file path | `hub/app.py` |

The hub sidebar lists every project and loads that folder’s `src.product.main()` (same path as each project’s own `app.py`).

## Live URLs

| Project | Live URL |
| --- | --- |
| Capstone Hub (all 18) | _Deploy `hub/app.py` on Streamlit Community Cloud, then paste URL here_ |

## Project folders

| Folder | Project |
| --- | --- |
| `01_AirScope` | AirScope |
| `02_TrafficPulse` | TrafficPulse |
| `03_TransitWise` | TransitWise |
| `04_RoadCare_AI` | RoadCare AI |
| `05_RainRoute` | RainRoute |
| `06_JalTrack` | JalTrack |
| `07_CleanGurugram` | CleanGurugram |
| `08_GreenMap_AI` | GreenMap AI |
| `09_ClassSense` | ClassSense |
| `10_FoodWise` | FoodWise |
| `11_LibraryLens` | LibraryLens |
| `12_AquaClass` | AquaClass |
| `13_BinSmart` | BinSmart |
| `14_PlantPal` | PlantPal |
| `15_DustWatch` | DustWatch |
| `16_ShopSmart` | ShopSmart |
| `17_ParkPulse` | ParkPulse |
| `18_CivicVoice` | CivicVoice |
| `99_Reserve_Projects` | Unassigned specs (`HomeEnergy_AI`, `SolarScope`) |

## Portfolio notes

Downloaded source files are unchanged. Where a measurement was not available, the screen says so, or it uses a file marked as a sample or a reference series. Data that could be downloaded from a public source is stored under that project’s `data/` folder. Where a source was missing, the application asks the group to collect rows and does not fill the gap with invented city data.

Pomila Raj (XII A) has already submitted an individual project and is not assigned here.

See also `PORTFOLIO_COMPLETION_REPORT.md`, `MASTER_REQUIREMENTS.md`, and `MASTER_PROJECT_GUIDELINES.md`.
