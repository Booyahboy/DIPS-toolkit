import secrets, string
import streamlit as st
import ui
from content import rate

st.title("Password Lab")
st.write("See what makes a password easy or hard to guess. Use made-up passwords only. The text is checked by this app and isn’t saved anywhere.")
a, b = ui.cols(2)
with a:
    p = st.text_input("Try a made-up password", placeholder="Type something to test it", autocomplete="off")
    if p:
        r = rate(p)
        st.progress(r["frac"])
        st.markdown(f"**{r['name']}**")
        for n in r["notes"]:
            st.markdown(f"- {n}")
    st.subheader("Fictional examples")
    for ex in ["kohli18", "Rahul@2005", "Hostel!!!1111", "tr4in-Mango-sunrise-47x"]:
        st.markdown(f"`{ex}`: {rate(ex)['name']}")
with b:
    st.subheader("Make a random password")
    n = st.slider("Length", 12, 24, 16)
    ALPHA = "".join(c for c in string.ascii_letters + string.digits if c not in "lI10O") + "!@#$%^&*-_=+?"
    if "gp" not in st.session_state or st.button("Generate another", use_container_width=True):
        st.session_state.gp = ""
    st.session_state.gp = st.session_state.gp if len(st.session_state.gp) == n else "".join(secrets.choice(ALPHA) for _ in range(n))
    st.code(st.session_state.gp, language=None)
    st.caption("Use the copy icon, then save it in a password manager, not in notes.")
    st.subheader("What actually helps")
    st.markdown("1. **Length beats cleverness.** A long passphrase is stronger than *P@ssw0rd!*.\n2. **One password per account.** Start with email, banking and social media.\n3. **Use a password manager** such as Bitwarden, iCloud Keychain or Google Password Manager.\n4. **Add 2FA** so a stolen password isn’t enough.")

