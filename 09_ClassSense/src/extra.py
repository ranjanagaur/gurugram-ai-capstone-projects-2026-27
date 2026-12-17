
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
