import json, sqlite3
from pathlib import Path
import pandas as pd
import streamlit as st
from uc_discovery.config import DB_PATH
from uc_discovery.db import connect

st.set_page_config(page_title="UC Discovery Engine",page_icon="🔎",layout="wide")
st.title("Urban Company · Discovery Engine")
st.caption("Evidence-first analysis of public conversations about home services in India.")
st.info("Research prototype. Public reviews and discussions are a biased sample, not a representative view of all Urban Company customers. No 90-day repeat behaviour is inferred without explicit evidence.")

if not DB_PATH.exists():
    st.warning("No local evidence database found. Initialise the pipeline and collect/import public evidence first.")
    st.code("python -m uc_discovery.cli init")
    st.stop()

conn=connect()
total=conn.execute("SELECT COUNT(*) FROM evidence").fetchone()[0]
labelled=conn.execute("SELECT COUNT(*) FROM ai_labels").fetchone()[0]
human=conn.execute("SELECT COUNT(*) FROM human_labels").fetchone()[0]
a,b,c=st.columns(3); a.metric("Evidence records",total); b.metric("AI-labelled",labelled); c.metric("Human-labelled",human)
src=pd.read_sql_query("SELECT source,COUNT(*) AS records FROM evidence GROUP BY source ORDER BY records DESC",conn)
if not src.empty:
    st.subheader("Corpus coverage")
    st.bar_chart(src.set_index("source"))
    st.dataframe(src,use_container_width=True,hide_index=True)
else: st.write("No evidence collected yet.")

st.subheader("Evidence browser")
q=st.text_input("Search evidence text")
source_options=["All"]+[r[0] for r in conn.execute("SELECT DISTINCT source FROM evidence ORDER BY source")]
source=st.selectbox("Source",source_options)
sql="SELECT e.id,e.source,e.source_type,e.published_at,e.category,e.city,e.title,e.text,e.source_url,a.labels_json FROM evidence e LEFT JOIN ai_labels a ON a.evidence_id=e.id WHERE 1=1"
params=[]
if source!="All": sql+=" AND e.source=?"; params.append(source)
if q: sql+=" AND e.text LIKE ?"; params.append(f"%{q}%")
sql+=" ORDER BY e.published_at DESC LIMIT 300"
df=pd.read_sql_query(sql,conn,params=params)
for _,r in df.iterrows():
    with st.expander(f"{r['source']} · {r['category']} · {r['published_at'] or 'date unknown'}"):
        st.write(r["text"])
        st.caption(f"City: {r['city']} · Type: {r['source_type']}")
        st.markdown(f"[Open original source]({r['source_url']})")
        if r["labels_json"]:
            try: st.json(json.loads(r["labels_json"]))
            except Exception: st.write("Stored AI label could not be parsed.")
st.subheader("Evaluation")
st.write("Human labels must be entered before agreement scores are meaningful.")
eval_rows=conn.execute("SELECT COUNT(*) FROM human_labels h JOIN ai_labels a ON a.evidence_id=h.evidence_id").fetchone()[0]
st.metric("AI vs human comparable records",eval_rows)
conn.close()
