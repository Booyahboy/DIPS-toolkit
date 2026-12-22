import streamlit as st
import ui

a, b = ui.cols([3, 2])
with a:
    st.markdown("# Make your phone harder to hack in five minutes.")
    st.write("A student guide to passwords, scams and public Wi-Fi. Answer ten questions, then fix the three things that matter most.")
    if st.button("Start the 10-question check", type="primary", use_container_width=True):
        st.switch_page("views/check.py")
    if st.button("I think I’ve been scammed or hacked", key="hack", use_container_width=True):
        st.switch_page("views/incident.py")
    st.markdown('<div class="chips"><span>No sign-up</span><span>Never asks for real passwords</span><span>About 5 minutes</span></div>', unsafe_allow_html=True)
    st.caption("Educational guidance only. DIPS doesn’t scan your accounts or guarantee you’re secure.")
with b:
    st.subheader("How it works")
    st.markdown("1. **Check your habits.** Ten quick questions: Yes, No or Not sure.\n2. **Fix what matters first.** Up to three next steps, highest risk first.\n3. **Learn at your own pace.** Short guides and scam practice, written for students.")
    st.subheader("More in the toolkit")
    for page, icon, label, desc in [("views/passwords.py", "🔑", "Password Lab", "What makes a password strong, with fictional examples."),
                                    ("views/scams.py", "⚠️", "Scam Practice", "Spot the warning signs in realistic student scenarios."),
                                    ("views/guides.py", "📖", "Visual Guides", "Step-by-step: Wi-Fi, app permissions, 2FA and more.")]:
        st.page_link(page, label=label, icon=icon)
        st.caption(desc)
st.divider()
ui.feedback()
st.caption("An Interdisciplinary Design Thinking project, Department of Computer Science and Engineering (Cyber Security), Dayananda Sagar College of Engineering.")

