"""
Gurugram Capstone Hub — one Streamlit entry for all 18 Class XII projects.

Deploy on Streamlit Community Cloud with:
  Main file path: hub/app.py
  Repo: ranjanagaur/gurugram-ai-capstone-projects-2026-27
  Branch: main

Each project folder is a thin `app.py` → `src.product.main()`. The hub switches
`sys.path`, clears cached `src.*` modules, and calls that same entry.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import streamlit as st

REPO_ROOT = Path(__file__).resolve().parents[1]
HOME = "Home (gallery)"

PROJECTS = [
    "01_AirScope",
    "02_TrafficPulse",
    "03_TransitWise",
    "04_RoadCare_AI",
    "05_RainRoute",
    "06_JalTrack",
    "07_CleanGurugram",
    "08_GreenMap_AI",
    "09_ClassSense",
    "10_FoodWise",
    "11_LibraryLens",
    "12_AquaClass",
    "13_BinSmart",
    "14_PlantPal",
    "15_DustWatch",
    "16_ShopSmart",
    "17_ParkPulse",
    "18_CivicVoice",
]

PROJECT_ROOTS = {str((REPO_ROOT / name).resolve()) for name in PROJECTS}


def _install_page_config_guard() -> None:
    """Projects each call st.set_page_config; only the first call in a session may run."""
    if getattr(st, "_hub_page_config_guard", False):
        return
    original = st.set_page_config

    def _guarded(*args, **kwargs):
        if st.session_state.get("_hub_page_config_done"):
            return
        try:
            original(*args, **kwargs)
            st.session_state["_hub_page_config_done"] = True
        except Exception:
            st.session_state["_hub_page_config_done"] = True

    st.set_page_config = _guarded  # type: ignore[method-assign]
    st._hub_page_config_guard = True  # type: ignore[attr-defined]


def _load_meta(folder: str) -> dict:
    path = REPO_ROOT / folder / "src" / "spec.json"
    if not path.is_file():
        return {"title": folder, "tagline": ""}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {"title": folder, "tagline": ""}


def _purge_src_modules() -> None:
    for name in list(sys.modules):
        if name == "src" or name.startswith("src."):
            del sys.modules[name]


def prepare_project_path(folder: str) -> Path:
    """Point `import src` at one Capstone folder. Used by the hub and local checks."""
    root = (REPO_ROOT / folder).resolve()
    if not (root / "src" / "product.py").is_file():
        raise FileNotFoundError(f"Missing src/product.py in {folder}")
    kept = []
    for entry in sys.path:
        try:
            resolved = str(Path(entry).resolve())
        except Exception:
            kept.append(entry)
            continue
        if resolved in PROJECT_ROOTS and resolved != str(root):
            continue
        kept.append(entry)
    sys.path[:] = kept
    if str(root) in sys.path:
        sys.path.remove(str(root))
    sys.path.insert(0, str(root))
    os.chdir(root)
    _purge_src_modules()
    return root


def _clear_non_hub_state() -> None:
    for key in list(st.session_state.keys()):
        if key.startswith("_hub"):
            continue
        del st.session_state[key]


def _inject_contrast_css(meta: dict) -> None:
    """Align Streamlit theme tokens with the studio palette.

    Cloud loads hub/repo theme only. Dark studios paint .stApp dark via CSS while
    Streamlit widgets still use the hub light textColor (near-black) — unreadable.
    Push ink/bg onto theme variables and common text selectors after product.main().
    """
    colors = meta.get("colors") or {}
    bg = colors.get("bg", "#f4f6f8")
    ink = colors.get("ink", "#12141a")
    panel = colors.get("panel", "#ffffff")
    muted = colors.get("muted", "#5c6578")
    line = colors.get("line", "#d5dae3")
    st.markdown(
        f"""
        <style>
        :root {{
          --text-color: {ink} !important;
          --secondary-text-color: {muted} !important;
          --background-color: {bg} !important;
          --secondary-background-color: {panel} !important;
        }}
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stHeader"],
        [data-testid="stToolbar"] {{
          background-color: {bg} !important;
          color: {ink} !important;
        }}
        .stMarkdown, .stMarkdown p, .stMarkdown li, .stMarkdown span,
        .stText, .stCaption, label,
        [data-testid="stMarkdownContainer"],
        [data-testid="stWidgetLabel"],
        [data-testid="stMetricValue"],
        [data-testid="stMetricLabel"],
        [data-testid="stMetricDelta"],
        [data-testid="stExpander"] summary,
        .stSelectbox, .stRadio, .stMultiSelect,
        div[data-baseweb="select"] > div,
        .stAlert, .stDataFrame {{
          color: {ink} !important;
        }}
        section[data-testid="stSidebar"] {{
          background-color: {panel} !important;
          color: {ink} !important;
          border-right: 1px solid {line};
        }}
        section[data-testid="stSidebar"] .stMarkdown,
        section[data-testid="stSidebar"] label,
        section[data-testid="stSidebar"] p {{
          color: {ink} !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def _run_project(folder: str) -> None:
    previous = st.session_state.get("_hub_active_project")
    if previous != folder:
        _clear_non_hub_state()
        st.session_state["_hub_active_project"] = folder

    root = prepare_project_path(folder)
    meta = _load_meta(folder)
    from src.product import main  # noqa: WPS433 — intentional project switch

    try:
        import src.shell as shell  # noqa: WPS433

        if shell.ROOT.resolve() != root:
            st.warning(
                f"Path mismatch for {folder}: shell.ROOT={shell.ROOT} expected={root}"
            )
    except Exception:
        pass

    main()
    # After studio CSS so hub contrast rules win over default light textColor.
    _inject_contrast_css(meta)


def _show_gallery() -> None:
    st.markdown(
        """
        <style>
        .stApp, [data-testid="stAppViewContainer"] {
          background-color: #f4f6f8 !important;
          color: #12141a !important;
        }
        .stMarkdown, .stMarkdown p, label, [data-testid="stMarkdownContainer"] {
          color: #12141a !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.title("Gurugram AI Capstone Hub")
    st.caption(
        "Delhi Public School, Sushant Lok · Class XII AI · Session 2026–27 · "
        "Mentor: Ms. Ranjana Gaur"
    )
    st.write(
        "Eighteen independent Streamlit studios share this one Cloud entry. "
        "Pick a project in the sidebar (or a button below) to open its full app."
    )
    st.divider()

    cols = st.columns(2)
    for index, folder in enumerate(PROJECTS):
        meta = _load_meta(folder)
        with cols[index % 2]:
            st.subheader(meta.get("title") or folder)
            st.caption(folder)
            tagline = (meta.get("tagline") or "").strip()
            if tagline:
                st.write(tagline)
            if st.button(f"Open {meta.get('title') or folder}", key=f"open_{folder}"):
                st.session_state["_hub_choice"] = folder
                st.rerun()
            st.write("")


def main() -> None:
    _install_page_config_guard()

    if "_hub_choice" not in st.session_state:
        st.session_state["_hub_choice"] = HOME

    st.set_page_config(
        page_title="Gurugram Capstone Hub",
        page_icon="●",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    options = [HOME, *PROJECTS]

    def _label(folder: str) -> str:
        if folder == HOME:
            return HOME
        title = _load_meta(folder).get("title") or folder
        return f"{folder} — {title}"

    labels = [_label(item) for item in options]
    current = st.session_state["_hub_choice"]
    try:
        index = options.index(current)
    except ValueError:
        index = 0
        st.session_state["_hub_choice"] = HOME

    with st.sidebar:
        st.markdown("### Capstone Hub")
        st.caption("One Cloud app · 18 studios")
        picked = st.selectbox("Open", labels, index=index)
        st.session_state["_hub_choice"] = options[labels.index(picked)]
        st.divider()
        st.caption("Source: gurugram-ai-capstone-projects-2026-27")

    choice = st.session_state["_hub_choice"]
    if choice == HOME:
        st.session_state["_hub_active_project"] = None
        _show_gallery()
        return

    try:
        _run_project(choice)
    except Exception as exc:  # noqa: BLE001 — surface Cloud build/runtime errors
        st.error(f"Could not open `{choice}`.")
        st.exception(exc)


main()
