# DIPS Toolkit (Streamlit)
Pages are in `views/`, shared content and scoring in `content.py`, optional storage in `store.py`.
Score weights and scam answers stay on the server, because Streamlit runs your Python there.

## Run locally
    pip install -r requirements.txt
    streamlit run app.py

## Deploy (free): Streamlit Community Cloud
1. Push this folder to a GitHub repo (`app.py` at the top level).
2. Go to share.streamlit.io, sign in with GitHub, choose New app, pick the repo, set the main file to `app.py`, then Deploy.
3. You get a link such as `yourname-dips.streamlit.app`. Make a QR code from it for your poster.

## Optional: keep feedback and anonymous stats (Supabase)
Run in the Supabase SQL editor:
    create table checks   (id bigint generated always as identity primary key, score int not null, created_at timestamptz default now());
    create table feedback (id bigint generated always as identity primary key, helpful boolean not null, comment text, created_at timestamptz default now());
    alter table checks enable row level security; alter table feedback enable row level security;
In the app's Settings, then Secrets on Streamlit Cloud, add:
    [supabase]
    url = "https://YOUR-PROJECT.supabase.co"
    key = "YOUR-SERVICE-ROLE-KEY"
Without secrets the app works and stores nothing.
