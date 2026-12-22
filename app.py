import streamlit as st

import ui

mode = ui.detect()  # must run before set_page_config so the layout can follow the device
st.set_page_config(page_title="DIPS Toolkit", page_icon="🛡️", layout="wide" if mode == "desktop" else "centered",
                   initial_sidebar_state="expanded" if mode == "desktop" else "collapsed")
ui.inject()

st.navigation([
    st.Page("views/home.py", title="Home", icon="🏠", default=True),
    st.Page("views/check.py", title="Security self-check", icon="✅", url_path="self-check"),
    st.Page("views/passwords.py", title="Password Lab", icon="🔑", url_path="password-lab"),
    st.Page("views/scams.py", title="Scam Practice", icon="⚠️", url_path="scam-practice"),
    st.Page("views/guides.py", title="Visual Guides", icon="📖", url_path="guides"),
    st.Page("views/incident.py", title="Incident Help", icon="🚨", url_path="incident-help"),
    st.Page("views/about.py", title="About and privacy", icon="ℹ️", url_path="about"),
]).run()
