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

## Live demos

**Capstone Hub (all 18 in one app):**  
https://ranjanagaur-gurugram-ai-capstone-projects-2026-27-hubapp-kqanyd.streamlit.app/

| Project | Folder | Live demo URL |
| --- | --- | --- |
| Capstone Hub | `hub/app.py` | https://ranjanagaur-gurugram-ai-capstone-projects-2026-27-hubapp-kqanyd.streamlit.app/ |
| AirScope | `01_AirScope` | https://ranjanagaur-gurugram-ai-capstone-projects-01-airscopeapp-v3w5jg.streamlit.app/ |
| TrafficPulse | `02_TrafficPulse` | _pending — Create app with Main file `02_TrafficPulse/app.py`_ |
| TransitWise | `03_TransitWise` | _pending — Create app with Main file `03_TransitWise/app.py`_ |
| RoadCare AI | `04_RoadCare_AI` | _pending — Create app with Main file `04_RoadCare_AI/app.py`_ |
| RainRoute | `05_RainRoute` | _pending — Create app with Main file `05_RainRoute/app.py`_ |
| JalTrack | `06_JalTrack` | _pending — Create app with Main file `06_JalTrack/app.py`_ |
| CleanGurugram | `07_CleanGurugram` | _pending — Create app with Main file `07_CleanGurugram/app.py`_ |
| GreenMap AI | `08_GreenMap_AI` | _pending — Create app with Main file `08_GreenMap_AI/app.py`_ |
| ClassSense | `09_ClassSense` | _pending — Create app with Main file `09_ClassSense/app.py`_ |
| FoodWise | `10_FoodWise` | _pending — Create app with Main file `10_FoodWise/app.py`_ |
| LibraryLens | `11_LibraryLens` | _pending — Create app with Main file `11_LibraryLens/app.py`_ |
| AquaClass | `12_AquaClass` | _pending — Create app with Main file `12_AquaClass/app.py`_ |
| BinSmart | `13_BinSmart` | _pending — Create app with Main file `13_BinSmart/app.py`_ |
| PlantPal | `14_PlantPal` | _pending — Create app with Main file `14_PlantPal/app.py`_ |
| DustWatch | `15_DustWatch` | _pending — Create app with Main file `15_DustWatch/app.py`_ |
| ShopSmart | `16_ShopSmart` | _pending — Create app with Main file `16_ShopSmart/app.py`_ |
| ParkPulse | `17_ParkPulse` | _pending — Create app with Main file `17_ParkPulse/app.py`_ |
| CivicVoice | `18_CivicVoice` | _pending — Create app with Main file `18_CivicVoice/app.py`_ |

**Per-project Create app settings (same for each):** Repository `ranjanagaur/gurugram-ai-capstone-projects-2026-27`, Branch `main`, Main file path as in the table. Streamlit Cloud has no public create API — after each Deploy, paste the `*.streamlit.app` URL (batches OK) so this table can be filled and pushed.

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
