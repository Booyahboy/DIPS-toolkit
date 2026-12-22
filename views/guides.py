import streamlit as st
import ui
from content import GUIDES

st.title("Visual Guides")
st.write("Short, iPhone-first steps with Android notes. Menu names can differ slightly between versions.")
open_id = st.session_state.pop("open_guide", None)
h = (len(GUIDES) + 1) // 2
a, b = ui.cols(2)
for col, items in ((a, GUIDES[:h]), (b, GUIDES[h:])):
    with col:
        for gid, title, steps in items:
            with st.expander(title, expanded=(gid == open_id)):
                st.markdown("\n".join(f"{n}. {s}" for n, s in enumerate(steps, 1)))
