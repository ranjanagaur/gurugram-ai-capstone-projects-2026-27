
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
