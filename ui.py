import streamlit as st
import store

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;800&family=Source+Sans+3:wght@400;600&display=swap');
html,body,[class*="css"],.stMarkdown{font-family:'Source Sans 3',system-ui,sans-serif}
h1,h2,h3{font-family:'Bricolage Grotesque',Georgia,serif!important;letter-spacing:-.01em}
h1{font-weight:800!important;line-height:1.1!important}
#MainMenu,footer,[data-testid="stToolbar"]{visibility:hidden}
.block-container{max-width:40rem;padding:2rem 1.25rem 4rem}
.stButton>button,.stFormSubmitButton>button{min-height:3.25rem;border-radius:12px;font-weight:600;font-size:1rem;width:100%}
.st-key-hack button{background:#b3261e;color:#fff;border:0}.st-key-hack button:hover{background:#8f1d17;color:#fff}
.call{display:block;text-align:center;background:#b3261e;color:#fff!important;padding:.9rem;border-radius:12px;font-weight:600;text-decoration:none;margin:.5rem 0 1rem}
.chips span{display:inline-block;border:1px solid #d5dde8;background:#fff;border-radius:99px;padding:2px 14px;margin:0 8px 8px 0;font-size:.9rem}
.score{font:800 3.2rem/1 'Bricolage Grotesque',Georgia,serif;color:#0b7a75}
.msg{background:#fff;border-left:4px solid #0b7a75;border-radius:8px;padding:.9rem 1rem;margin:.5rem 0 1rem;font-size:1.05rem}
</style>"""


def detect():
    """Pick the layout once per visit: phone/tablet user agents get the narrow layout. ?view=desktop or ?view=phone overrides."""
    ss = st.session_state
    if "mode" not in ss:
        v = st.query_params.get("view", "")
        ua = st.context.headers.get("User-Agent", "").lower()
        mobile = any(k in ua for k in ("iphone", "android", "mobile", "ipad"))
        ss.mode = v if v in ("desktop", "phone") else ("phone" if mobile else "desktop")
    return ss.mode


def desktop():
    return st.session_state.get("mode") == "desktop"


def cols(spec):
    """Real columns on desktop. On phone, stacked containers in the same order."""
    if desktop():
        return st.columns(spec)
    return [st.container() for _ in range(len(spec) if isinstance(spec, list) else spec)]


def inject():
    st.markdown(CSS.replace("40rem", "72rem") if desktop() else CSS, unsafe_allow_html=True)


def feedback():
    st.subheader("Was this useful?")
    if st.session_state.get("fb_done"):
        st.success("Thanks. Your feedback was saved without any personal details.")
        return
    with st.form("fb", clear_on_submit=True):
        c = st.text_area("Anything we should fix? (optional)", max_chars=300)
        yes = st.form_submit_button("Yes, useful", type="primary")
        no = st.form_submit_button("Not really")
        if yes or no:
            print({"helpful": bool(yes), "comment": c.strip()})
            store.record("feedback", {"helpful": bool(yes), "comment": c.strip()})
            st.session_state.fb_done = True
            st.rerun()

