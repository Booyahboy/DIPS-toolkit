import streamlit as st
import ui
from content import INCIDENTS

st.title("Incident Help")
st.write("Take a breath. This is fixable, and acting early helps most.")
a, b = ui.cols(2)
with a:
    st.markdown('<a class="call" href="tel:1930">Call the cybercrime helpline: 1930</a>', unsafe_allow_html=True)
    c = st.radio("What happened?", list(INCIDENTS), index=None)
with b:
    if c:
        st.caption("Do these in order:")
        st.markdown("\n".join(f"{n}. {s}" for n, s in enumerate(INCIDENTS[c], 1)))
    else:
        st.caption("Choose what happened to see your steps.")
