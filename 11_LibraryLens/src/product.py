"""LibraryLens. Catalogue metadata is Open Library, not the school shelves."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src import shell
from src.spec import SPEC

MENUS = [
    "Library Dashboard",
    "Book Catalogue",
    "Advanced Search",
    "Book Details",
    "AI Recommendations",
    "Subject Explorer",
    "Reading Analytics",
    "Catalogue Management",
    "Availability Management",
    "Reports",
    "Model Performance",
    "Settings",
]


def main() -> None:
    shell.ensure_table(
        "availability",
        {"work_key": "TEXT", "status": "TEXT", "copies": "INTEGER", "data_origin": "TEXT"},
    )
    shell.ensure_table(
        "imported_books",
        {"title": "TEXT", "authors": "TEXT", "subjects": "TEXT", "isbn": "TEXT", "data_origin": "TEXT"},
    )
    shell.launch(
        SPEC,
        [
            ("Library Dashboard", dashboard),
            ("Book Catalogue", catalogue),
            ("Advanced Search", search),
            ("Book Details", details),
            ("AI Recommendations", recommend),
            ("Subject Explorer", subjects),
            ("Reading Analytics", analytics),
            ("Catalogue Management", manage),
            ("Availability Management", availability),
            ("Reports", reports),
            ("Model Performance", performance),
            ("Settings", settings),
        ],
    )


def books() -> pd.DataFrame:
    return shell.load_csv("data/processed/catalogue.csv")


def dashboard(spec: dict) -> None:
    frame = books()
    if not shell.require(frame, "Catalogue file not found."):
        return
    shell.kpis(
        [
            ("Works", f"{len(frame):,}"),
            ("With an ISBN", str(frame["isbn"].astype(str).str.len().gt(3).sum())),
            ("Imported rows", str(len(shell.read_table("imported_books")))),
            ("Availability notes", str(len(shell.read_table("availability")))),
        ]
    )
    st.caption("Open Library search results are not the school library's accession register.")
    query = st.text_input("Search the catalogue", placeholder="Title, author, or subject")
    if query:
        mask = False
        for column in ("title", "authors", "subjects"):
            mask = mask | frame[column].astype(str).str.contains(query, case=False, na=False)
        shell.show_table(frame[mask].head(12), file_name="librarylens_quick.csv")
    first = frame["subjects"].fillna("").astype(str).str.split(";").str[0].str.strip()
    top = first[first.str.len() > 0].value_counts().head(8)
    shell.bar_chart(spec, top.index, top.values, "Most common first subject in this download")


def catalogue(spec: dict) -> None:
    frame = books()
    query = st.text_input("Title, author, or subject")
    if query:
        mask = False
        for column in ("title", "authors", "subjects", "isbn"):
            mask = mask | frame[column].astype(str).str.contains(query, case=False, na=False)
        frame = frame[mask]
    shell.show_table(frame, file_name="librarylens_catalogue.csv")


def search(spec: dict) -> None:
    frame = books()
    title = st.text_input("Title contains")
    author = st.text_input("Author contains")
    subject = st.text_input("Subject contains")
    year_min = st.number_input("Published from", value=0, step=1)
    work = frame
    if title:
        work = work[work["title"].astype(str).str.contains(title, case=False, na=False)]
    if author:
        work = work[work["authors"].astype(str).str.contains(author, case=False, na=False)]
    if subject:
        work = work[work["subjects"].astype(str).str.contains(subject, case=False, na=False)]
    if year_min:
        work = work[pd.to_numeric(work["first_publish_year"], errors="coerce").fillna(0) >= year_min]
    st.caption(f"{len(work)} works match. School availability is unknown unless a note was saved.")
    shell.show_table(work, file_name="librarylens_search.csv")


def details(spec: dict) -> None:
    frame = books()
    if frame.empty:
        st.info("Catalogue file not found.")
        return
    title = st.selectbox("Work", frame["title"].astype(str).tolist())
    row = frame[frame["title"].astype(str) == title].iloc[0]
    st.subheader(str(row["title"]))
    st.write(
        {
            "Authors": row["authors"],
            "Year": row["first_publish_year"],
            "Subjects": row["subjects"],
            "ISBN": row["isbn"],
            "Language": row["language"],
            "Pages": row["pages"],
            "Open Library key": row["work_key"],
            "School shelf": row["school_catalogue_status"],
        }
    )


def recommend(spec: dict) -> None:
    import joblib

    frame = books()
    path = shell.ROOT / "models" / "recommender.joblib"
    if not path.exists() or frame.empty:
        st.info("The recommender file is missing.")
        return
    bundle = joblib.load(path)
    train = bundle["train_index"]
    vector = bundle["vectorizer"]
    title = st.selectbox("Find books near this one", train["title"].astype(str).tolist())
    query = train[train["title"].astype(str) == title].iloc[0]
    query_text = f"{query['title']} {query['subjects']}".lower()
    matrix = vector.transform((train["title"] + " " + train["subjects"]).str.lower())
    scores = (vector.transform([query_text]) @ matrix.T).toarray().ravel()
    order = scores.argsort()[::-1]
    rows = []
    for index in order:
        if str(train.iloc[index]["work_key"]) == str(query["work_key"]):
            continue
        rows.append(
            {
                "title": train.iloc[index]["title"],
                "authors": train.iloc[index]["authors"],
                "subjects": train.iloc[index]["subjects"],
                "similarity": round(float(scores[index]), 3),
            }
        )
        if len(rows) == 5:
            break
    st.caption("Similarity is TF-IDF cosine on title and subjects. It is not a record of what a student borrowed.")
    shell.show_table(pd.DataFrame(rows), file_name="librarylens_recommendations.csv")
    metrics = shell.read_metrics()
    if metrics.get("limitation"):
        st.warning(metrics["limitation"])


def subjects(spec: dict) -> None:
    frame = books()
    first = frame["subjects"].fillna("").astype(str).str.split(";").str[0].str.strip()
    counts = first[first.str.len() > 0].value_counts().head(15)
    shell.bar_chart(spec, counts.index, counts.values, "First listed subject")
    shell.show_table(counts.rename("works").reset_index().rename(columns={"index": "subject"}), file_name="librarylens_subjects.csv")


def analytics(spec: dict) -> None:
    frame = books()
    st.info("Borrowing and reading time are not in the Open Library file, so they are not charted.")
    years = pd.to_numeric(frame["first_publish_year"], errors="coerce").dropna()
    if not years.empty:
        shell.kpis([("Earliest year", f"{int(years.min())}"), ("Latest year", f"{int(years.max())}"), ("Works with a year", str(len(years)))])
    st.caption("A publication year is not a count of how often the book was read at school.")


def manage(spec: dict) -> None:
    st.subheader("Import a CSV")
    st.caption("Imported rows are stored beside the Open Library file. They are not marked as the school collection unless you already know that they are.")
    upload = st.file_uploader("CSV with title, authors, subjects, isbn", type="csv")
    if upload is not None:
        incoming = pd.read_csv(upload)
        needed = {"title", "authors", "subjects", "isbn"}
        if not needed.issubset(set(incoming.columns)):
            st.error("The CSV needs columns: title, authors, subjects, isbn.")
        elif st.button("Import rows"):
            for row in incoming.to_dict("records"):
                shell.insert_row(
                    "imported_books",
                    {
                        "title": str(row.get("title", "")),
                        "authors": str(row.get("authors", "")),
                        "subjects": str(row.get("subjects", "")),
                        "isbn": str(row.get("isbn", "")),
                        "data_origin": "imported_csv_not_verified_as_school_stock",
                    },
                )
            st.success(f"Imported {len(incoming)} rows into the local database.")
    imported = shell.read_table("imported_books")
    shell.show_table(imported, file_name="librarylens_imported.csv")
    combined = pd.concat(
        [books()[["title", "authors", "subjects", "isbn"]], imported[["title", "authors", "subjects", "isbn"]]]
        if not imported.empty
        else [books()[["title", "authors", "subjects", "isbn"]]],
        ignore_index=True,
    )
    st.download_button("Export catalogue CSV", combined.to_csv(index=False).encode("utf-8"), "librarylens_export.csv", "text/csv")


def availability(spec: dict) -> None:
    frame = books()
    st.info("Open Library does not know if the school owns a copy. A status appears only after you save one.")
    title = st.selectbox("Work", frame["title"].astype(str).tolist())
    row = frame[frame["title"].astype(str) == title].iloc[0]
    status = st.selectbox("Status you are recording", ["Unknown", "On shelf", "Issued", "Not in the school library"])
    copies = st.number_input("Copies, if you counted them", min_value=0, value=0)
    if st.button("Save availability"):
        shell.insert_row(
            "availability",
            {
                "work_key": str(row["work_key"]),
                "status": status,
                "copies": int(copies),
                "data_origin": "librarian_note",
            },
        )
        st.success("Saved locally.")
    notes = shell.read_table("availability")
    if not notes.empty:
        merged = notes.merge(frame[["work_key", "title"]], on="work_key", how="left")
        shell.show_table(merged, file_name="librarylens_availability.csv")


def reports(spec: dict) -> None:
    frame = books()
    lines = [
        f"Open Library works: {len(frame)}",
        "These records are catalogue metadata, not the school inventory.",
        f"Availability notes: {len(shell.read_table('availability'))}",
        f"Imported CSV rows: {len(shell.read_table('imported_books'))}",
    ]
    st.subheader("Report")
    for line in lines:
        st.markdown(f"- {line}")
    shell.pdf_download(spec, "Catalogue summary", lines, "librarylens_report.pdf")


def performance(spec: dict) -> None:
    shell.show_model_card()


def settings(spec: dict) -> None:
    shell.settings_page(
        spec,
        [
            "Catalogue: data/processed/catalogue.csv from the Open Library Search API.",
            "Recommendations use models/recommender.joblib (TF-IDF on title and subject).",
            "Availability and imports stay in database/local.db.",
        ],
    )
