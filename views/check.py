import streamlit as st
import store, ui
from content import QUESTIONS as Q, evaluate, go

st.session_state.setdefault("ci", 0)
st.session_state.setdefault("ca", {})
i = st.session_state.ci


def answer(qid, val):
    st.session_state.ca[qid] = val
    st.session_state.ci += 1


def back():
    st.session_state.ci -= 1


def restart():
    st.session_state.ci, st.session_state.ca = 0, {}
    st.session_state.pop("recorded", None)


st.title("Security self-check")
if i < len(Q):
    _, mid, _ = ui.cols([1, 2, 1])
    with mid:
        st.progress((i + 1) / len(Q))
        st.caption(f"Question {i + 1} of {len(Q)}. Your answers are scored on the server and never stored.")
        st.subheader(Q[i][1])
        for label, val in (("Yes", "yes"), ("No", "no"), ("Not sure", "unsure")):
            st.button(label, key=f"a_{val}", on_click=answer, args=(Q[i][0], val), use_container_width=True,
                      type="primary" if val == "yes" else "secondary")
        if i:
            st.button("Back", on_click=back)
else:
    r = evaluate(st.session_state.ca)
    if not st.session_state.get("recorded"):
        store.record("checks", {"score": r["score"]})  # the score only, nothing identifying
        st.session_state.recorded = True
    left, right = ui.cols([1, 2])
    with left:
        st.caption("Your result")
        st.markdown(f'<div class="score">{r["score"]}%</div>', unsafe_allow_html=True)
        st.subheader(r["level"])
    with right:
        st.write("Do these first:") if r["steps"] else st.success("No gaps found. Re-check every few months.")
        for s in r["steps"]:
            with st.container(border=True):
                st.markdown(f"**{s['title']}**")
                st.write(s["tip"])
                if st.button("Open the guide", key=f"g_{s['id']}"):
                    go(s["guide"])
        st.button("Retake the check", on_click=restart, use_container_width=True)

            st.write(s["tip"])
            if st.button("Open the guide", key=f"g_{s['id']}"):
                go(s["guide"])
    st.button("Retake the check", on_click=restart, use_container_width=True)
