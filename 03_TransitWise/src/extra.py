
import requests
import streamlit as st

def live(_frame):
    st.subheader("Feed status")
    url = "https://maps.reclaim.city/gurugram/rt/status.json"
    try:
        response = requests.get(url, timeout=8, headers={"User-Agent": "DPS-SushantLok-educational"})
        response.raise_for_status()
        st.json(response.json())
        st.caption("This status document comes from the reclaim.city community mirror of a Gurugram bus feed. It is not an official GMCBL system. Vehicle positions are published as protobuf and are not drawn on this page.")
    except Exception:
        st.warning("Live data unavailable — displaying the latest available historical or collected observations.")

def attach(spec):
    spec.setdefault("extra_pages", {})["live"] = live
