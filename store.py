"""Optional storage in Supabase. Add [supabase] url and key to Streamlit secrets to switch it on.
Without it, nothing is stored (feedback is only printed to the app log)."""
import json, urllib.request
import streamlit as st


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
