"""All content and logic. Runs server-side, so scam answers and score weights are never sent to the browser."""
import math, re
import streamlit as st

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
TARGET = {"/guides": "views/guides.py", "/scam-practice": "views/scams.py", "/password-lab": "views/passwords.py"}


def go(link):
    """Switch to the page a next-step points at; '#id' opens that guide."""
    path, _, anchor = link.partition("#")
    st.session_state.open_guide = anchor or None
    st.switch_page(TARGET[path])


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
