import streamlit as st
from content import GUIDES

st.title("Visual Guides")
st.write("Short, iPhone-first steps with Android notes. Menu names can differ slightly between versions.")
open_id = st.session_state.pop("open_guide", None)
for gid, title, steps in GUIDES:
    with st.expander(title, expanded=(gid == open_id)):
        st.markdown("\n".join(f"{n}. {s}" for n, s in enumerate(steps, 1)))
