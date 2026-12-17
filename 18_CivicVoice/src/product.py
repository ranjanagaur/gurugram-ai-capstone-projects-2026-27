"""CivicVoice. Categories come from a model trained on authored examples, not from official complaints."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src import civic_nlp, shell
from src.spec import SPEC

MENUS = [
    "Civic Intelligence Dashboard",
    "Submit Observation",
    "Complaint Explorer",
    "AI Categorisation",
    "Sentiment Analysis",
    "Issue Trends",
    "Civic Issue Map",
    "Area Comparison",
    "Priority Analysis",
    "Reports",
    "Model Performance",
    "Settings",
]


def main() -> None:
    civic_nlp.train()
    shell.ensure_table(
        "observations",
        {
            "saved_at": "TEXT",
            "text": "TEXT",
            "zone": "TEXT",
            "latitude": "REAL",
            "longitude": "REAL",
            "category": "TEXT",
            "confidence": "REAL",
            "sentiment": "TEXT",
            "priority": "INTEGER",
            "data_origin": "TEXT",
        },
    )
    shell.launch(
        SPEC,
        [
            ("Civic Intelligence Dashboard", dashboard),
            ("Submit Observation", submit),
            ("Complaint Explorer", explorer),
            ("AI Categorisation", categorise),
            ("Sentiment Analysis", sentiment_page),
            ("Issue Trends", trends),
            ("Civic Issue Map", issue_map),
            ("Area Comparison", areas),
            ("Priority Analysis", priority),
            ("Reports", reports),
            ("Model Performance", performance),
            ("Settings", settings),
        ],
    )


def observations() -> pd.DataFrame:
    return shell.read_table("observations")


def corpus() -> pd.DataFrame:
    return shell.load_csv("data/processed/training_corpus.csv")


def _store(text: str, zone: str, latitude, longitude) -> dict:
    result = civic_nlp.classify(text)
    shell.insert_row(
        "observations",
        {
            "saved_at": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M"),
            "text": text.strip(),
            "zone": zone,
            "latitude": latitude,
            "longitude": longitude,
            "category": result["category"],
            "confidence": result["confidence"],
            "sentiment": result["sentiment"],
            "priority": result["priority"],
            "data_origin": "local_observation_not_submitted_to_authority",
        },
    )
    return result


def dashboard(spec: dict) -> None:
    frame = observations()
    training = corpus()
    shell.kpis(
        [
            ("Local observations", str(len(frame))),
            ("Training examples", str(len(training))),
            ("Categories", "7"),
        ]
    )
    st.warning("Saving an observation keeps it on this computer. It is not filed with MCG, GMDA, or any other authority.")
    if frame.empty:
        st.caption("The training corpus is authored example text used to fit the classifier. It is not a dump of city complaints.")
        counts = training["category"].value_counts() if not training.empty else None
    else:
        counts = frame["category"].value_counts()
    if counts is not None and not counts.empty:
        shell.bar_chart(spec, counts.index, counts.values, "Categories in the rows currently counted")


def submit(spec: dict) -> None:
    st.warning("This form does not submit a complaint to a government portal.")
    zones = shell.load_csv("data/processed/sampling_zones.csv")
    if zones.empty:
        zones = pd.DataFrame({"zone": ["Gurugram"], "latitude": [28.4595], "longitude": [77.0266]})
    with st.form("obs"):
        text = st.text_area("What you observed")
        zone = st.selectbox("Area", zones["zone"].astype(str).tolist())
        if st.form_submit_button("Classify and save"):
            if len(text.strip()) < 8:
                st.error("Write a short description first.")
            else:
                centre = zones[zones["zone"].astype(str) == zone].iloc[0]
                result = _store(text, zone, float(centre["latitude"]), float(centre["longitude"]))
                shell.kpis(
                    [
                        ("Category", result["category"]),
                        ("Confidence", f"{result['confidence']:.2f}"),
                        ("Sentiment", result["sentiment"]),
                        ("Priority", str(result["priority"])),
                    ]
                )
                st.caption("The map point is the sampling centre for the area you chose, not a surveyed address. Priority is a local score, not an official severity.")


def explorer(spec: dict) -> None:
    frame = observations()
    if frame.empty:
        st.info("No local observation yet. The training examples are listed below and are not city complaints.")
        shell.show_table(corpus(), file_name="civicvoice_training_examples.csv")
        return
    query = st.text_input("Search text")
    category = st.selectbox("Category", ["All"] + sorted(frame["category"].dropna().unique()))
    work = frame
    if query:
        work = work[work["text"].astype(str).str.contains(query, case=False, na=False)]
    if category != "All":
        work = work[work["category"] == category]
    shell.show_table(work, file_name="civicvoice_observations.csv")


def categorise(spec: dict) -> None:
    st.subheader("Try the classifier without saving")
    text = st.text_area("Sentence")
    if st.button("Categorise") and text.strip():
        result = civic_nlp.classify(text)
        shell.kpis(
            [
                ("Category", result["category"]),
                ("Confidence", f"{result['confidence']:.2f}"),
                ("Sentiment", result["sentiment"]),
            ]
        )
        st.caption("The model was trained on authored examples. A high confidence still does not file a complaint.")


def sentiment_page(spec: dict) -> None:
    st.subheader("Word-list sentiment")
    st.caption("Sentiment is a count of positive and negative words in a short list. It is not a deep language model.")
    frame = observations()
    if frame.empty:
        demo = civic_nlp.sentiment(st.text_input("Try a sentence", value="The drain is blocked and the road is flooded"))
        st.write({"sentiment": demo[0], "score": demo[1]})
        return
    counts = frame["sentiment"].value_counts()
    shell.bar_chart(spec, counts.index, counts.values, "Sentiment of saved observations")


def trends(spec: dict) -> None:
    frame = observations()
    if frame.empty:
        st.info("Trends start when observations are saved. Training examples are not plotted as a city trend.")
        return
    frame["day"] = frame["saved_at"].astype(str).str.slice(0, 10)
    counts = frame.groupby(["day", "category"]).size().reset_index(name="notes")
    shell.bar_chart(spec, counts["day"], counts["notes"], "Observations by the day they were saved")
    shell.show_table(counts, file_name="civicvoice_trends.csv")


def issue_map(spec: dict) -> None:
    frame = observations()
    st.caption("Pins use the sampling centre of the area chosen on the form. They are not official complaint locations.")
    if frame.empty or frame["latitude"].dropna().empty:
        st.info("Save an observation to place a pin.")
        return
    shell.map_points(spec, frame, popup_cols=["category", "sentiment", "zone", "text", "priority"], value_col="priority")


def areas(spec: dict) -> None:
    frame = observations()
    if frame.empty:
        st.info("No saved observations to compare.")
        return
    counts = frame["zone"].value_counts()
    shell.bar_chart(spec, counts.index, counts.values, "Local observations by area")


def priority(spec: dict) -> None:
    st.caption("Priority adds a category weight and one point when the word list is negative. It is not an official ranking.")
    frame = observations()
    if frame.empty:
        st.info("No saved observations.")
        return
    shell.show_table(frame.sort_values("priority", ascending=False), file_name="civicvoice_priority.csv")


def reports(spec: dict) -> None:
    frame = observations()
    lines = [
        "Observations are stored locally and are not submitted to MCG or GMDA.",
        f"Saved observations: {len(frame)}",
        f"Authored training examples: {len(corpus())}",
    ]
    if not frame.empty:
        for category, count in frame["category"].value_counts().items():
            lines.append(f"{category}: {count}")
    for line in lines:
        st.markdown(f"- {line}")
    shell.pdf_download(spec, "Local civic observations", lines, "civicvoice_report.pdf")


def performance(spec: dict) -> None:
    metrics = civic_nlp.train()
    shell.kpis(
        [
            ("Held-out accuracy", f"{metrics['test_accuracy']:.3f}"),
            ("Macro F1", f"{metrics['test_macro_f1']:.3f}"),
            ("Test sentences", str(metrics["test_rows"])),
        ]
    )
    st.caption(metrics["split"])
    st.warning(metrics["limitation"])
    shell.show_table(corpus(), file_name="civicvoice_corpus.csv")


def settings(spec: dict) -> None:
    shell.settings_page(
        spec,
        [
            "Classifier: models/complaint_classifier.joblib, trained on data/processed/training_corpus.csv.",
            "Your observations: database/local.db.",
            "Nothing is sent to a municipal complaints portal.",
        ],
    )
