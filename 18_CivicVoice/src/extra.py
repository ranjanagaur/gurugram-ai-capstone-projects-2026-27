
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
