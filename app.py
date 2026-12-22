# DIPS Toolkit: Digital Identity & Privacy Shield. Single-file Streamlit app.
# Run:  streamlit run app.py     Deploy: Streamlit Community Cloud, main file app.py
import json, math, random, re, secrets, string, urllib.request
import streamlit as st

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;800&family=Source+Sans+3:wght@400;600&display=swap');
html,body,[class*="css"],.stMarkdown{font-family:'Source Sans 3',system-ui,sans-serif}
h1,h2,h3{font-family:'Bricolage Grotesque',Georgia,serif!important;letter-spacing:-.01em}
h1{font-weight:800!important;line-height:1.1!important}
footer{visibility:hidden}
.block-container{max-width:40rem;padding:4.5rem 1.25rem 4rem}
.stButton>button,.stFormSubmitButton>button{min-height:3.25rem;border-radius:12px;font-weight:600;font-size:1rem;width:100%}
.st-key-hack button{background:#b3261e;color:#fff;border:0}.st-key-hack button:hover{background:#8f1d17;color:#fff}
.call{display:block;text-align:center;background:#b3261e;color:#fff!important;padding:.9rem;border-radius:12px;font-weight:600;text-decoration:none;margin:.5rem 0 1rem}
.chips span{display:inline-block;border:1px solid rgba(127,127,127,.35);background:rgba(127,127,127,.12);border-radius:99px;padding:2px 14px;margin:0 8px 8px 0;font-size:.9rem}
.score{font:800 3.2rem/1 'Bricolage Grotesque',Georgia,serif;color:#1fa39a}
.msg{background:rgba(127,127,127,.12);border-left:4px solid #1fa39a;border-radius:8px;padding:.9rem 1rem;margin:.5rem 0 1rem;font-size:1.05rem}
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
            record("feedback", {"helpful": bool(yes), "comment": c.strip()})
            st.session_state.fb_done = True
            st.rerun()

mode = detect()  # must run before set_page_config so the layout can follow the device
st.set_page_config(page_title="DIPS Toolkit", page_icon="🛡️", layout="wide" if mode == "desktop" else "centered",
                   initial_sidebar_state="expanded" if mode == "desktop" else "collapsed")
inject()

# All content and logic. Runs server-side, so scam answers and score weights are never sent to the browser.

# id, question (Yes = safe habit), weight 1-3, next-step title, tip, guide link
QUESTIONS = [
    ("email2fa", "Is two-step login (2FA) turned on for your email?", 3,
     "Turn on 2FA for your email",
     "Your email resets every other account. Use an authenticator app, not SMS, if you can.", "/guides#2fa"),
    ("otp", "Do you refuse to share OTPs, even with someone who says they’re from your bank or college?", 3,
     "Never share an OTP",
     "No real bank, college or delivery agent asks for an OTP. Hang up and call the number on your card.", "/scam-practice"),
    ("unique", "Do you use a different password for each important account?", 3,
     "Stop reusing passwords",
     "Start with email, banking and social media. A password manager remembers them for you.", "/password-lab"),
    ("lock", "Is your phone locked with a passcode or biometrics?", 2,
     "Lock your phone",
     "Use a 6-digit passcode or longer. Set auto-lock to 30 seconds.", "/guides#lock"),
    ("links", "Do you avoid tapping links in messages from unknown senders?", 2,
     "Pause before you tap",
     "Urgent offers, fines and ‘KYC expired’ texts are classic scams. Open the official app instead.", "/scam-practice"),
    ("wifi", "Is auto-join turned off for open Wi-Fi networks?", 2,
     "Stop auto-joining open Wi-Fi",
     "Fake hotspots copy real names. Forget networks you don’t need and prefer mobile data for banking.", "/guides#wifi"),
    ("updates", "Do your phone and laptop install updates within a week?", 2,
     "Install pending updates",
     "Updates fix the holes attackers use. Turn on automatic updates.", "/guides#updates"),
    ("perms", "Have you checked app permissions in the last 3 months?", 1,
     "Review app permissions",
     "Remove location, mic and contacts access from apps that don’t need them.", "/guides#permissions"),
    ("findmy", "Can you find or wipe your phone remotely if it’s lost?", 1,
     "Turn on Find My",
     "Enable Find My (iPhone) or Find My Device (Android) before you need it.", "/guides#findmy"),
    ("logout", "Do you log out of accounts on shared or lab computers?", 1,
     "Log out on shared computers",
     "Use a private window and sign out every time. Closing the tab is not enough.", "/guides#shared"),
]
VALUE = {"yes": 1.0, "unsure": 0.5, "no": 0.0}


def evaluate(answers):
    total = sum(q[2] for q in QUESTIONS)
    got, risky = 0.0, []
    for qid, _, w, title, tip, guide in QUESTIONS:
        v = VALUE[answers.get(qid, "unsure")]
        got += w * v
        if v < 1:
            risky.append((-w, v, title, tip, guide, qid))
    risky.sort()
    score = round(100 * got / total)
    level = "Strong habits" if score >= 80 else "Good start" if score >= 50 else "Needs attention"
    steps = [{"id": r[5], "title": r[2], "tip": r[3], "guide": r[4]} for r in risky[:3]]
    return {"score": score, "level": level, "steps": steps}


S = [
 ("kyc", "SMS", "Dear customer, your KYC expires today. Update now or your account will be blocked: http://sbx-kyc-update.in/verify", "scam",
  "Banks don’t block accounts over an SMS link. The web address isn’t the bank’s official site.",
  ["Urgent deadline and a threat", "Link to an unfamiliar domain", "Asks you to ‘update’ details by tapping"]),
 ("fee", "WhatsApp", "Hi! Selected for an internship at a top MNC. Pay ₹1,500 registration fee on this number to confirm your seat. Only 3 slots left.", "scam",
  "Real internships don’t charge you to join. Fake scarcity is meant to rush you.",
  ["Fee to get a job", "Payment to a personal number", "‘Limited slots’ pressure"]),
 ("debit", "SMS", "SBX Bank: ₹450 debited from A/c XX1234 at a store. Not you? Call the number printed on your card.", "safe",
  "It’s an alert, not a request. It has no link and asks for no OTP or PIN. It sends you to the number on your own card.",
  []),
 ("parcel", "Phone call", "I’m calling from the delivery company. Your parcel is stuck. Please read me the OTP you just received so I can release it.", "scam",
  "An OTP approves an action on your account. No delivery agent needs it.",
  ["Asks for an OTP", "Unexpected call about a parcel", "Creates a small problem you must fix now"]),
 ("erp", "Email", "You asked to reset your college portal password a minute ago. If this was you, open the portal by typing its address yourself. If not, ignore this email.", "safe",
  "You started the reset, and the message tells you to type the address yourself, not click. Ignoring it is safe.",
  []),
 ("collect", "UPI app", "Collect request of ₹5,000 from ‘Cashback Team’. Approve to receive your reward.", "scam",
  "You never need to approve or enter a PIN to receive money. A collect request takes money out.",
  ["‘Approve to receive’ is backwards", "Reward you didn’t earn", "Vague sender name"]),
 ("collab", "Instagram DM", "Brand collab! Send ₹2,000 for shipping and we’ll send your free product kit and pay you ₹10,000.", "scam",
  "Genuine brands pay creators and don’t ask for money first. This is an advance-fee scam.",
  ["Money first, reward later", "Too-good payout", "Unknown account"]),
 ("scholar", "Class group", "Scholarship form closes tonight! Fill your Aadhaar and bank details here: bit.ly/schol-form-now", "scam",
  "Forwards can come from a hacked friend’s account. Shortened links hide the destination, and the form asks for sensitive details. Check the official scholarship site instead.",
  ["Deadline tonight", "Shortened link", "Asks for Aadhaar and bank details"]),
 ("otp", "SMS", "Your login code is 482913. Don’t share it with anyone. (You just tried to log in yourself.)", "safe",
  "You triggered this code yourself, and the message warns you not to share it. Just don’t give it to anyone.",
  []),
]
BY_ID = {s[0]: s for s in S}



GUIDES = [('2fa',
  'Turn on two-step login (2FA)',
  ['**Apple ID:** Settings, tap your name, Sign-In & Security, Two-Factor Authentication.',
   '**Google:** myaccount.google.com/security, then 2-Step Verification. Prefer an authenticator app or '
   'passkey over SMS.',
   '**Instagram:** Settings, Accounts Center, Password and security, Two-factor authentication.',
   'Save the backup codes somewhere safe, not on the same phone.']),
 ('lock',
  'Lock your phone properly',
  ['**iPhone:** Settings, Face ID & Passcode, Change Passcode, Passcode Options, Custom Numeric Code (6 '
   'digits or more).',
   'Settings, Display & Brightness, Auto-Lock, 30 Seconds.',
   '**Android:** Settings, Security, Screen lock. Choose PIN or password, not a pattern.']),
 ('wifi',
  'Stay safe on public and hostel Wi-Fi',
  ['**iPhone:** Settings, Wi-Fi, tap ⓘ next to a network, turn off Auto-Join. Keep Private Wi-Fi Address on.',
   '**Android:** press and hold a network, then Forget.',
   'Fake hotspots copy real names. Confirm the exact name with staff before joining.',
   'Use mobile data for banking and UPI. Never click past a browser certificate warning.']),
 ('updates',
  'Install updates',
  ['**iPhone:** Settings, General, Software Update, Automatic Updates.',
   '**Android:** Settings, System, Software update.',
   '**Laptop:** Windows Update or macOS System Settings, General, Software Update.']),
 ('permissions',
  'Review app permissions',
  ['**iPhone:** Settings, Privacy & Security. Open Location Services, Microphone, Camera and Contacts.',
   '**Android:** Settings, Privacy, Permission manager.',
   'Switch off anything an app doesn’t clearly need. A torch app doesn’t need your contacts.']),
 ('findmy',
  'Be able to find a lost phone',
  ['**iPhone:** Settings, tap your name, Find My, Find My iPhone, and turn on Send Last Location.',
   '**Android:** Settings, Google, Find My Device.',
   'Write down your phone’s IMEI (dial *#06#) and keep it somewhere other than the phone.']),
 ('shared',
  'Use shared and lab computers safely',
  ['Open a private or incognito window.',
   'Untick “Keep me signed in” and never let the browser save passwords.',
   'Sign out of every account, then close the window. Closing the tab alone isn’t enough.'])]

INCIDENTS = {
 "I lost money (UPI, card or a fake link)": ["Call **1930** now. Money reported in the first hour is easiest to stop.",
  "Call your bank or UPI app’s helpline and block the card or UPI ID.",
  "Report at **cybercrime.gov.in**. Have transaction IDs, amounts and times ready.",
  "Screenshot the messages, numbers and payment receipts. Don’t delete anything.",
  "If you typed a password or OTP anywhere, change that password now.",
  "Tell a family member or your hostel warden. You aren’t at fault."],
 "My account was hacked": ["Use “Forgot password” in the official app or site. Don’t use links sent to you.",
  "Secure your email first, since it resets everything else. Change its password.",
  "Sign out of all devices and remove devices or apps you don’t recognise.",
  "Turn on 2FA (see Visual Guides).", "Warn your contacts not to click anything sent from the account.",
  "If the account was used for fraud, report at **cybercrime.gov.in**."],
 "My phone is lost or stolen": ["Use Find My (iPhone) or Find My Device (Android) to mark it as lost and lock it.",
  "Call your mobile operator to block the SIM.",
  "Block the handset at **sancharsaathi.gov.in**. Have your IMEI and police complaint details ready.",
  "Change your email and banking passwords from another device.",
  "Remove the phone from your accounts’ signed-in devices."],
 "Someone is threatening me with photos or chats": ["This isn’t your fault. Don’t pay. Paying rarely makes it stop.",
  "Don’t delete anything. Screenshot the threats, the profile and the phone number.",
  "Stop replying. Block them only after you’ve saved the evidence.",
  "Report at **cybercrime.gov.in** or call **1930**.",
  "For intimate images, **StopNCII.org** can help block them from spreading.",
  "Talk to someone you trust: family, your warden or a college counsellor."],
}
TARGET = {"/guides": "guides", "/scam-practice": "scams", "/password-lab": "passwords"}


def go(link):
    """Switch to the page a next-step points at; '#id' opens that guide."""
    path, _, anchor = link.partition("#")
    st.session_state.open_guide = anchor or None
    st.switch_page(PAGES[TARGET[path]])


COMMON = ["password", "123456", "qwerty", "iloveyou", "admin", "welcome", "letmein", "abc123", "india",
          "dsce", "monkey", "cricket", "kohli", "dhoni", "pass@123", "football"]


def rate(p):
    """Rough teaching heuristic, not a real password cracker."""
    pool = sum(n for pat, n in (("[a-z]", 26), ("[A-Z]", 26), ("[0-9]", 10), ("[^a-zA-Z0-9]", 33)) if re.search(pat, p))
    b, notes, low = len(p) * math.log2(pool or 1), [], p.lower()
    if any(w in low for w in COMMON): b = min(b, 20); notes.append("Contains a very common word.")
    if re.search(r"(.)\1{2,}", p): b *= .7; notes.append("Repeated characters.")
    if re.search(r"(012|123|234|345|456|567|678|789|abc|qwe|asd)", low): b *= .7; notes.append("Contains a keyboard or number sequence.")
    if re.search(r"(19|20)\d{2}", p): b -= 6; notes.append("Looks like a year. Birth years are easy to guess.")
    if re.match(r"^[A-Za-z]{3,10}[@!#$._-]?\d{1,4}[!@#$]?$", p): b = min(b, 30); notes.append("A word plus numbers is the most common pattern attackers try first.")
    if len(p) < 12: notes.append("Under 12 characters. Longer is stronger.")
    b = max(0, b)
    name = "Very weak" if b < 28 else "Weak" if b < 40 else "Okay" if b < 60 else "Strong" if b < 80 else "Very strong"
    return {"bits": b, "frac": min(1, b / 80), "name": name, "notes": notes}


# Optional storage in Supabase. Add [supabase] url and key to Streamlit secrets to switch it on.
# Without it, nothing is stored (feedback is only printed to the app log).


def _cfg():
    try:
        return st.secrets["supabase"]["url"].rstrip("/"), st.secrets["supabase"]["key"]
    except Exception:
        return None


def _call(method, path, body=None):
    cfg = _cfg()
    if not cfg:
        return None
    url, key = cfg
    h = {"apikey": key, "Authorization": "Bearer " + key, "Content-Type": "application/json"}
    req = urllib.request.Request(f"{url}/rest/v1/{path}", method=method, headers=h,
                                 data=json.dumps(body).encode() if body is not None else None)
    try:
        with urllib.request.urlopen(req, timeout=4) as r:
            return r.read()
    except Exception as e:  # storage problems must never break the app
        print("store error:", type(e).__name__)


def record(table, row):
    _call("POST", table, row)


@st.cache_data(ttl=60)
def stats():
    if not _cfg():
        return None
    c = json.loads(_call("GET", "checks?select=score&limit=10000") or "[]")
    f = json.loads(_call("GET", "feedback?select=helpful&limit=10000") or "[]")
    return {"checks": len(c), "avg": round(sum(x["score"] for x in c) / len(c)) if c else 0,
            "feedback": len(f), "helpful": sum(1 for x in f if x["helpful"])}


def page_home():
    a, b = cols([3, 2])
    with a:
        st.markdown("# Make your phone harder to hack in five minutes.")
        st.write("A student guide to passwords, scams and public Wi-Fi. Answer ten questions, then fix the three things that matter most.")
        if st.button("Start the 10-question check", type="primary", use_container_width=True):
            st.switch_page(PAGES["check"])
        if st.button("I think I’ve been scammed or hacked", key="hack", use_container_width=True):
            st.switch_page(PAGES["incident"])
        st.markdown('<div class="chips"><span>No sign-up</span><span>Never asks for real passwords</span><span>About 5 minutes</span></div>', unsafe_allow_html=True)
        st.caption("Educational guidance only. DIPS doesn’t scan your accounts or guarantee you’re secure.")
    with b:
        st.subheader("How it works")
        st.markdown("1. **Check your habits.** Ten quick questions: Yes, No or Not sure.\n2. **Fix what matters first.** Up to three next steps, highest risk first.\n3. **Learn at your own pace.** Short guides and scam practice, written for students.")
        st.subheader("More in the toolkit")
        for page, icon, label, desc in [(PAGES["passwords"], "🔑", "Password Lab", "What makes a password strong, with fictional examples."),
                                        (PAGES["scams"], "⚠️", "Scam Practice", "Spot the warning signs in realistic student scenarios."),
                                        (PAGES["guides"], "📖", "Visual Guides", "Step-by-step: Wi-Fi, app permissions, 2FA and more.")]:
            st.page_link(page, label=label, icon=icon)
            st.caption(desc)
    st.divider()
    feedback()
    st.caption("An Interdisciplinary Design Thinking project, Department of Computer Science and Engineering (Cyber Security), Dayananda Sagar College of Engineering.")


def page_check():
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
        _, mid, _ = cols([1, 2, 1])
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
            record("checks", {"score": r["score"]})  # the score only, nothing identifying
            st.session_state.recorded = True
        left, right = cols([1, 2])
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


def page_passwords():
    st.title("Password Lab")
    st.write("See what makes a password easy or hard to guess. Use made-up passwords only. The text is checked by this app and isn’t saved anywhere.")
    a, b = cols(2)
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


def page_scams():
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
        a, b = cols(2)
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


def page_guides():
    st.title("Visual Guides")
    st.write("Short, iPhone-first steps with Android notes. Menu names can differ slightly between versions.")
    open_id = st.session_state.pop("open_guide", None)
    h = (len(GUIDES) + 1) // 2
    a, b = cols(2)
    for col, items in ((a, GUIDES[:h]), (b, GUIDES[h:])):
        with col:
            for gid, title, steps in items:
                with st.expander(title, expanded=(gid == open_id)):
                    st.markdown("\n".join(f"{n}. {s}" for n, s in enumerate(steps, 1)))


def page_incident():
    st.title("Incident Help")
    st.write("Take a breath. This is fixable, and acting early helps most.")
    a, b = cols(2)
    with a:
        st.markdown('<a class="call" href="tel:1930">Call the cybercrime helpline: 1930</a>', unsafe_allow_html=True)
        c = st.radio("What happened?", list(INCIDENTS), index=None)
    with b:
        if c:
            st.caption("Do these in order:")
            st.markdown("\n".join(f"{n}. {s}" for n, s in enumerate(INCIDENTS[c], 1)))
        else:
            st.caption("Choose what happened to see your steps.")


def page_about():
    _, mid, _ = cols([1, 3, 1])
    with mid:
        st.title("About and privacy")
        st.write("DIPS is an Interdisciplinary Design Thinking project by students of Computer Science and Engineering (Cyber Security) at Dayananda Sagar College of Engineering.")
        st.subheader("What we collect")
        st.markdown("- Self-check answers are scored on the server and **not stored**. Only the final score (a number) is counted, with no name, device or IP address.\n- Feedback you send is stored with your optional comment. Please don’t include personal details.\n- No sign-up and no trackers. The password tester runs on the server and nothing it receives is saved.")
        st.subheader("What DIPS is not")
        st.write("It isn’t an antivirus, a scanner or a recovery service. It can’t fix your accounts or guarantee you’re secure. It teaches habits.")
        st.subheader("Live numbers")
        s = stats()
        st.write(f"{s['checks']} self-checks completed, average score {s['avg']}%. {s['helpful']} of {s['feedback']} people found DIPS useful." if s else "Live numbers aren’t switched on yet.")
        st.subheader("Sources")
        st.markdown("- [National Cyber Crime Reporting Portal](https://cybercrime.gov.in) and helpline 1930\n- [Sanchar Saathi](https://sancharsaathi.gov.in) for lost or stolen phones\n- [CERT-In](https://www.cert-in.org.in) advisories\n- [Apple Support](https://support.apple.com) for iPhone settings\n- [StopNCII.org](https://stopncii.org)")
        feedback()


Q = QUESTIONS
PAGES = {
    "home": st.Page(page_home, title="Home", icon="🏠", default=True),
    "check": st.Page(page_check, title="Security self-check", icon="✅", url_path="self-check"),
    "passwords": st.Page(page_passwords, title="Password Lab", icon="🔑", url_path="password-lab"),
    "scams": st.Page(page_scams, title="Scam Practice", icon="⚠️", url_path="scam-practice"),
    "guides": st.Page(page_guides, title="Visual Guides", icon="📖", url_path="guides"),
    "incident": st.Page(page_incident, title="Incident Help", icon="🚨", url_path="incident-help"),
    "about": st.Page(page_about, title="About and privacy", icon="ℹ️", url_path="about"),
}
st.navigation(list(PAGES.values())).run()
