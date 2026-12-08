import json
import pandas as pd
import streamlit as st
from uc_discovery.config import DB_PATH
from uc_discovery.db import connect

st.set_page_config(page_title="Urban Company | Discovery Engine", page_icon="UC", layout="wide")

st.markdown("""
<style>
:root { --uc-purple:#6E42E5; --uc-purple-soft:#F5F2FD; --uc-ink:#0F0F0F; --uc-body:#545454; --uc-muted:#757575; --uc-border:#E3E3E3; --uc-band:#F5F5F5; --uc-green:#07794C; }
html, body, [class*="css"] { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; color:var(--uc-ink); }
.stApp { background:#FFFFFF; }
.block-container { max-width:1440px; padding-top:2rem; padding-bottom:3rem; }
.uc-topline { height:5px; background:var(--uc-purple); border-radius:8px; margin-bottom:22px; }
.uc-brand { display:flex; align-items:center; gap:12px; margin-bottom:6px; }
.uc-mark { width:42px; height:42px; display:flex; align-items:center; justify-content:center; background:#0F0F0F; color:white; border-radius:10px; font-weight:800; letter-spacing:-1px; font-size:18px; }
.uc-brand-name { font-size:14px; font-weight:700; letter-spacing:.02em; color:var(--uc-body); }
.uc-kicker { color:var(--uc-purple); text-transform:uppercase; letter-spacing:.12em; font-size:11px; font-weight:800; margin-top:22px; }
.uc-title { font-size:34px; line-height:1.15; font-weight:750; letter-spacing:-1.2px; color:var(--uc-ink); margin:5px 0 8px; }
.uc-subtitle { color:var(--uc-body); font-size:15px; max-width:850px; line-height:1.55; }
.uc-note { background:var(--uc-purple-soft); border-left:3px solid var(--uc-purple); padding:12px 15px; border-radius:8px; color:#393044; font-size:13px; margin:20px 0; }
[data-testid="stMetric"] { background:#fff; border:1px solid var(--uc-border); border-radius:10px; padding:16px 18px; }
[data-testid="stMetricLabel"] { color:var(--uc-muted); }
[data-testid="stMetricValue"] { color:var(--uc-ink); font-weight:750; }
div[data-testid="stExpander"] { border:1px solid var(--uc-border); border-radius:8px; }
.stButton>button { border-radius:8px; border:1px solid #C5B4F5; color:var(--uc-purple); background:#fff; font-weight:650; }
.stButton>button:hover { border-color:var(--uc-purple); color:var(--uc-purple); background:var(--uc-purple-soft); }
a { color:var(--uc-purple) !important; }
hr { border-color:var(--uc-border); }
.uc-footer { color:var(--uc-muted); font-size:11px; border-top:1px solid var(--uc-border); margin-top:34px; padding-top:14px; }
</style>
<div class="uc-topline"></div>
<div class="uc-brand"><div class="uc-mark">UC</div><div class="uc-brand-name">URBAN COMPANY <span style="color:#A0A0A0;font-weight:400">/ RESEARCH LAB</span></div></div>
<div class="uc-kicker">Consumer growth · Evidence intelligence</div>
<div class="uc-title">Understanding what brings customers back.</div>
<div class="uc-subtitle">An evidence-first discovery engine analysing public conversations about home services in India — from the moment a need emerges to the decision to book again.</div>
<div class="uc-note"><b>Research integrity:</b> Public feedback is not representative of all customers and over-indexes on strong experiences. The engine treats posts as directional evidence, never as a direct measurement of 90-day repeat booking.</div>
""", unsafe_allow_html=True)

if not DB_PATH.exists():
    st.warning("No local evidence database found. Initialise the pipeline and collect/import public evidence first.")
    st.code("python -m uc_discovery.cli init")
    st.stop()

conn=connect()
total=conn.execute("SELECT COUNT(*) FROM evidence").fetchone()[0]
labelled=conn.execute("SELECT COUNT(*) FROM ai_labels").fetchone()[0]
human=conn.execute("SELECT COUNT(*) FROM human_labels").fetchone()[0]
a,b,c=st.columns(3)
a.metric("Evidence records",total)
b.metric("AI-labelled records",labelled)
c.metric("Human-labelled records",human)

st.subheader("Research coverage")
src=pd.read_sql_query("SELECT source,COUNT(*) AS records FROM evidence GROUP BY source ORDER BY records DESC",conn)
if not src.empty:
    left,right=st.columns([1,1])
    with left: st.bar_chart(src.set_index("source"),color="#6E42E5")
    with right: st.dataframe(src,use_container_width=True,hide_index=True)
else:
    st.info("No evidence has been collected yet. Corpus figures will appear here after a verified collection run.")

st.subheader("Evidence browser")
q=st.text_input("Search public evidence",placeholder="Try: technician, price, cleaning, repeat...")
source_options=["All"]+[r[0] for r in conn.execute("SELECT DISTINCT source FROM evidence ORDER BY source")]
source=st.selectbox("Filter by source",source_options)
sql="SELECT e.id,e.source,e.source_type,e.published_at,e.category,e.city,e.title,e.text,e.source_url,a.labels_json FROM evidence e LEFT JOIN ai_labels a ON a.evidence_id=e.id WHERE 1=1"
params=[]
if source!="All": sql+=" AND e.source=?"; params.append(source)
if q: sql+=" AND e.text LIKE ?"; params.append(f"%{q}%")
sql+=" ORDER BY e.published_at DESC LIMIT 300"
df=pd.read_sql_query(sql,conn,params=params)
if df.empty:
    st.caption("No matching records in the current local corpus.")
for _,r in df.iterrows():
    with st.expander(f"{r['source']}  ·  {r['category']}  ·  {r['published_at'] or 'date unknown'}"):
        st.write(r["text"])
        st.caption(f"City: {r['city']}  ·  Type: {r['source_type']}")
        st.markdown(f"[Open original source]({r['source_url']})")
        if r["labels_json"]:
            try: st.json(json.loads(r["labels_json"]))
            except Exception: st.write("Stored AI label could not be parsed.")

st.subheader("AI quality evaluation")
st.write("Agreement is calculated only after human labels exist. An empty evaluation is not an accuracy score.")
eval_rows=conn.execute("SELECT COUNT(*) FROM human_labels h JOIN ai_labels a ON a.evidence_id=h.evidence_id").fetchone()[0]
st.metric("Records with both AI and human labels",eval_rows)
st.markdown('<div class="uc-footer">Independent research prototype · Not affiliated with or endorsed by Urban Company · Source content remains subject to its original terms</div>',unsafe_allow_html=True)
conn.close()
