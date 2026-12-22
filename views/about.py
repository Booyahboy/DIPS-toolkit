import streamlit as st
import store, ui

_, mid, _ = ui.cols([1, 3, 1])
with mid:
    st.title("About and privacy")
    st.write("DIPS is an Interdisciplinary Design Thinking project by students of Computer Science and Engineering (Cyber Security) at Dayananda Sagar College of Engineering.")
    st.subheader("What we collect")
    st.markdown("- Self-check answers are scored on the server and **not stored**. Only the final score (a number) is counted, with no name, device or IP address.\n- Feedback you send is stored with your optional comment. Please don’t include personal details.\n- No sign-up and no trackers. The password tester runs on the server and nothing it receives is saved.")
    st.subheader("What DIPS is not")
    st.write("It isn’t an antivirus, a scanner or a recovery service. It can’t fix your accounts or guarantee you’re secure. It teaches habits.")
    st.subheader("Live numbers")
    s = store.stats()
    st.write(f"{s['checks']} self-checks completed, average score {s['avg']}%. {s['helpful']} of {s['feedback']} people found DIPS useful." if s else "Live numbers aren’t switched on yet.")
    st.subheader("Sources")
    st.markdown("- [National Cyber Crime Reporting Portal](https://cybercrime.gov.in) and helpline 1930\n- [Sanchar Saathi](https://sancharsaathi.gov.in) for lost or stolen phones\n- [CERT-In](https://www.cert-in.org.in) advisories\n- [Apple Support](https://support.apple.com) for iPhone settings\n- [StopNCII.org](https://stopncii.org)")
    ui.feedback()
