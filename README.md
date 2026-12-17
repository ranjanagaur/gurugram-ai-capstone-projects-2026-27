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

Open the **Capstone Hub**, then choose the studio in the sidebar dropdown (or gallery buttons):

https://ranjanagaur-gurugram-ai-capstone-projects-2026-27-hubapp-kqanyd.streamlit.app/

| Project | Folder | Live demo |
| --- | --- | --- |
| Capstone Hub | `hub/app.py` | [Open Hub](https://ranjanagaur-gurugram-ai-capstone-projects-2026-27-hubapp-kqanyd.streamlit.app/) |
| AirScope | `01_AirScope` | [dedicated app](https://ranjanagaur-gurugram-ai-capstone-projects-01-airscopeapp-v3w5jg.streamlit.app/) · [Hub → select AirScope](https://ranjanagaur-gurugram-ai-capstone-projects-2026-27-hubapp-kqanyd.streamlit.app/) |
| TrafficPulse | `02_TrafficPulse` | [dedicated app](https://ranjanagaur-gurugram-ai-capstone-proj-02-trafficpulseapp-dzctmc.streamlit.app/) · [Hub → select TrafficPulse](https://ranjanagaur-gurugram-ai-capstone-projects-2026-27-hubapp-kqanyd.streamlit.app/) |
| TransitWise | `03_TransitWise` | [dedicated app](https://ranjanagaur-gurugram-ai-capstone-proje-03-transitwiseapp-t5lvf7.streamlit.app/) · [Hub → select TransitWise](https://ranjanagaur-gurugram-ai-capstone-projects-2026-27-hubapp-kqanyd.streamlit.app/) |
| RoadCare AI | `04_RoadCare_AI` | [dedicated app](https://ranjanagaur-gurugram-ai-capstone-proje-04-roadcare-aiapp-lkrzxs.streamlit.app/) · [Hub → select RoadCare AI](https://ranjanagaur-gurugram-ai-capstone-projects-2026-27-hubapp-kqanyd.streamlit.app/) |
| RainRoute | `05_RainRoute` | [dedicated app](https://ranjanagaur-gurugram-ai-capstone-project-05-rainrouteapp-7fzucw.streamlit.app/) · [Hub → select RainRoute](https://ranjanagaur-gurugram-ai-capstone-projects-2026-27-hubapp-kqanyd.streamlit.app/) |
| JalTrack | `06_JalTrack` | [dedicated app](https://ranjanagaur-gurugram-ai-capstone-projects-06-jaltrackapp-w8aynn.streamlit.app/) · [Hub → select JalTrack](https://ranjanagaur-gurugram-ai-capstone-projects-2026-27-hubapp-kqanyd.streamlit.app/) |
| CleanGurugram | `07_CleanGurugram` | [dedicated app](https://ranjanagaur-gurugram-ai-capstone-pro-07-cleangurugramapp-vhigiq.streamlit.app/) · [Hub → select CleanGurugram](https://ranjanagaur-gurugram-ai-capstone-projects-2026-27-hubapp-kqanyd.streamlit.app/) |
| GreenMap AI | `08_GreenMap_AI` | [dedicated app](https://ranjanagaur-gurugram-ai-capstone-proje-08-greenmap-aiapp-qqk4h7.streamlit.app/) · [Hub → select GreenMap AI](https://ranjanagaur-gurugram-ai-capstone-projects-2026-27-hubapp-kqanyd.streamlit.app/) |
| ClassSense | `09_ClassSense` | [Hub → select ClassSense](https://ranjanagaur-gurugram-ai-capstone-projects-2026-27-hubapp-kqanyd.streamlit.app/) _(dedicated pending)_ |
| FoodWise | `10_FoodWise` | [dedicated app](https://ranjanagaur-gurugram-ai-capstone-projects-10-foodwiseapp-imitek.streamlit.app/) · [Hub → select FoodWise](https://ranjanagaur-gurugram-ai-capstone-projects-2026-27-hubapp-kqanyd.streamlit.app/) |
| LibraryLens | `11_LibraryLens` | [dedicated app](https://ranjanagaur-gurugram-ai-capstone-proje-11-librarylensapp-ihprrx.streamlit.app/) · [Hub → select LibraryLens](https://ranjanagaur-gurugram-ai-capstone-projects-2026-27-hubapp-kqanyd.streamlit.app/) |
| AquaClass | `12_AquaClass` | [dedicated app](https://ranjanagaur-gurugram-ai-capstone-project-12-aquaclassapp-p7hb9l.streamlit.app/) · [Hub → select AquaClass](https://ranjanagaur-gurugram-ai-capstone-projects-2026-27-hubapp-kqanyd.streamlit.app/) |
| BinSmart | `13_BinSmart` | [dedicated app](https://ranjanagaur-gurugram-ai-capstone-projects-13-binsmartapp-njiyln.streamlit.app/) · [Hub → select BinSmart](https://ranjanagaur-gurugram-ai-capstone-projects-2026-27-hubapp-kqanyd.streamlit.app/) |
| PlantPal | `14_PlantPal` | [dedicated app](https://ranjanagaur-gurugram-ai-capstone-projects-14-plantpalapp-tboarj.streamlit.app/) · [Hub → select PlantPal](https://ranjanagaur-gurugram-ai-capstone-projects-2026-27-hubapp-kqanyd.streamlit.app/) |
| DustWatch | `15_DustWatch` | [Hub → select DustWatch](https://ranjanagaur-gurugram-ai-capstone-projects-2026-27-hubapp-kqanyd.streamlit.app/) _(dedicated pending)_ |
| ShopSmart | `16_ShopSmart` | [dedicated app](https://ranjanagaur-gurugram-ai-capstone-project-16-shopsmartapp-7cjqan.streamlit.app/) · [Hub → select ShopSmart](https://ranjanagaur-gurugram-ai-capstone-projects-2026-27-hubapp-kqanyd.streamlit.app/) |
| ParkPulse | `17_ParkPulse` | [dedicated app](https://ranjanagaur-gurugram-ai-capstone-project-17-parkpulseapp-nkqk8g.streamlit.app/) · [Hub → select ParkPulse](https://ranjanagaur-gurugram-ai-capstone-projects-2026-27-hubapp-kqanyd.streamlit.app/) |
| CivicVoice | `18_CivicVoice` | [dedicated app](https://ranjanagaur-gurugram-ai-capstone-projec-18-civicvoiceapp-hty9iy.streamlit.app/) · [Hub → select CivicVoice](https://ranjanagaur-gurugram-ai-capstone-projects-2026-27-hubapp-kqanyd.streamlit.app/) |

**Still pending dedicated apps:** `09_ClassSense`, `15_DustWatch` (Hub fallback above). See `deployment/STREAMLIT_CLOUD_CREATE_18.html` for Create-app shortcuts.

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
