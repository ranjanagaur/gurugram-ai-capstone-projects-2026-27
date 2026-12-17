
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
