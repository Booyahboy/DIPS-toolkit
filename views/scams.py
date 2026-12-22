import random
import streamlit as st
import ui
from content import S, BY_ID

ss = st.session_state
if "sq" not in ss:
    ss.sq, ss.si, ss.ok, ss.res = random.sample([s[0] for s in S], len(S)), 0, 0, None


def pick(choice):
    s = BY_ID[ss.sq[ss.si]]
    ss.res = (choice == s[3], s)
    ss.ok += choice == s[3]


def nxt():
    ss.si, ss.res = ss.si + 1, None


def again():
    for k in ("sq", "si", "ok", "res"):
        ss.pop(k, None)


st.title("Scam Practice")
st.write(f"{len(S)} fictional messages. Some are scams and some are safe. Decide which, then see the warning signs.")
if ss.si >= len(S):
    st.caption("Your score")
    st.markdown(f'<div class="score">{ss.ok} of {len(S)}</div>', unsafe_allow_html=True)
    st.write("Sharp eyes." if ss.ok >= len(S) - 1 else "Good. Review the ones you missed." if ss.ok >= 6 else "Worth another round. Scammers rely on speed, so slow down.")
    st.button("Practise again", on_click=again, use_container_width=True)
else:
    s = BY_ID[ss.sq[ss.si]]
    a, b = ui.cols(2)
    with a:
        st.caption(f"Message {ss.si + 1} of {len(S)}, via {s[1]}")
        st.markdown(f'<div class="msg">{s[2]}</div>', unsafe_allow_html=True)
    with b:
        if ss.res is None:
            st.button("It’s a scam", key="hack", on_click=pick, args=("scam",), use_container_width=True)
            st.button("Looks safe", on_click=pick, args=("safe",), use_container_width=True)
        else:
            ok, s = ss.res
            (st.success if ok else st.error)(f"{'Correct' if ok else 'Not quite'}: this one is {'a scam' if s[3] == 'scam' else 'safe'}.")
            st.write(s[4])
            if s[5]:
                st.caption("Look for:")
                st.markdown("\n".join(f"- {f}" for f in s[5]))
            st.button("Next message" if ss.si + 1 < len(S) else "See my score", on_click=nxt, type="primary", use_container_width=True)

