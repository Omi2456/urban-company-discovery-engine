import json
from pathlib import Path

import pandas as pd
import streamlit as st

DATA_PATH = Path("public_data/public_insights.json")

st.set_page_config(page_title="Urban Company | Evidence Intelligence", page_icon="UC", layout="wide")
st.markdown("""
<style>
.stApp{background:#fff;color:#17131f}
.block-container{max-width:1280px;padding-top:2rem}
.uc-line{height:5px;background:#6E42E5;border-radius:6px;margin-bottom:22px}
.uc-kicker{color:#6E42E5;font-size:12px;font-weight:800;letter-spacing:.14em;text-transform:uppercase}
.uc-title{font-size:36px;font-weight:800;letter-spacing:-1.1px;margin:4px 0}
.uc-sub{font-size:15px;color:#615c69;max-width:850px;line-height:1.55}
.uc-note{background:#F5F2FD;border-left:4px solid #6E42E5;padding:13px 16px;border-radius:7px;margin:18px 0}
[data-testid="stMetric"]{border:1px solid #e8e4ef;border-radius:10px;padding:14px}
</style>
<div class="uc-line"></div>
<div class="uc-kicker">Consumer growth · Public evidence</div>
<div class="uc-title">What brings customers back?</div>
<div class="uc-sub">An evidence-first exploration of public conversations about home services in India—from need recognition and provider choice to service outcomes and repeat consideration.</div>
""",unsafe_allow_html=True)

if not DATA_PATH.exists():
    st.info("The public aggregate dataset has not been published yet. This page intentionally does not read the private research database or display raw review text.")
    st.stop()

data=json.loads(DATA_PATH.read_text(encoding="utf-8"))
corpus=data.get("corpus",{})
pilot=data.get("ai_pilot",{})
screening=pilot.get("screening",{})
a,b,c,d=st.columns(4)
a.metric("Public records collected",f"{corpus.get('records',0):,}")
b.metric("Pass 1 screened",f"{screening.get('successfully_screened',0):,}")
c.metric("Pass 2 detailed labels",f"{pilot.get('successfully_labelled',0):,}")
d.metric("URL audit sample",f"{data.get('source_url_audit',{}).get('sampled_records',0):,}")
st.caption(f"Pass 1 candidates: {screening.get('candidate_records',0):,} · Screening failures: {screening.get('failed',0):,}")
if screening.get("by_source_language"):
    st.dataframe(pd.DataFrame([
        {"Source / language":key,
         "Screened":value.get("screened",0),
         "Candidates":value.get("candidates",0),
         "Failures":value.get("failed",0)}
        for key,value in screening["by_source_language"].items()
    ]),use_container_width=True,hide_index=True)

st.markdown('<div class="uc-note"><b>Interpretation guardrail:</b> These are public records, not unique customers or bookings. Reviews and forum posts are self-selected. A complaint or positive review does not prove repeat or non-repeat behaviour.</div>',unsafe_allow_html=True)

st.subheader("Source coverage")
source_data=corpus.get("by_source",{})
if source_data:
    frame=pd.DataFrame([{"Source":k.replace("_"," ").title(),"Records":v} for k,v in source_data.items()])
    st.bar_chart(frame.set_index("Source"))
else:
    st.caption("No verified source counts are available yet.")

coverage=corpus.get("source_coverage",[])
if coverage:
    st.caption("Collection coverage by platform (publication dates are source-provided; missing dates remain missing).")
    st.dataframe(pd.DataFrame([{
        "Source":row.get("source","").replace("_"," ").title(),
        "Records":row.get("records",0),
        "Earliest publication":row.get("first_published") or "Not available",
        "Latest publication":row.get("last_published") or "Not available",
        "Rated records":row.get("records_with_rating",0),
        "Languages":", ".join(f"{k}: {v}" for k,v in row.get("languages",{}).items())
    } for row in coverage]),use_container_width=True,hide_index=True)


historical= data.get("historical_ai_pilots",[])
if historical:
    st.subheader("Historical AI pilot runs")
    st.caption("These are real prior runs, kept separate from the current collection snapshot. Failed quota attempts are shown rather than hidden.")
    st.dataframe(pd.DataFrame([{
        "Run":item.get("run_id") or "Local",
        "Model":item.get("model",""),
        "Pass 1 screened":item.get("screened",0),
        "Candidates":item.get("candidates",0),
        "Pass 2 labels":item.get("detailed_labels",0),
        "Screening failures":item.get("screening_failures",0),
        "Exact quotes valid":f"{item.get('exact_quote_checks',{}).get('valid',0)}/{item.get('exact_quote_checks',{}).get('checked',0)}",
    } for item in historical]),use_container_width=True,hide_index=True)

st.subheader("What the AI pilot is extracting")
st.caption(f"Prompt version: {pilot.get('prompt_version','not available')} · Exploratory labels only; not a validated model score.")
st.caption(f"Records with schema issues: {pilot.get('records_with_schema_issues',0)} · Exact quote checks: {pilot.get('exact_quote_checks',{}).get('valid',0)}/{pilot.get('exact_quote_checks',{}).get('checked',0)} valid")
if pilot.get("labelled_by_source_language"):
    st.dataframe(pd.DataFrame([{"Source / language":k,"AI-labelled records":v} for k,v in pilot["labelled_by_source_language"].items()]),use_container_width=True,hide_index=True)
counts=pilot.get("counts",{})
for key,title in [("friction_theme","Friction themes"),("journey_stage","Journey stages"),("category","Service categories"),("planned_reactive_or_avoided","Need context"),("repeat_evidence","Explicit repeat evidence"),("recommendation_source","Who influenced the choice"),("household_context","Household context"),("acquisition_channel","Discovery channel")]:
    values=counts.get(key,{})
    with st.expander(title,expanded=(key=="friction_theme")):
        if values:
            frame=pd.DataFrame([{"Label":k.replace("_"," ").title(),"Records":v} for k,v in values.items() if k not in ("unknown","not_stated")])
            if not frame.empty: st.bar_chart(frame.set_index("Label"))
            else: st.caption("No non-unknown labels in the current pilot.")
        else:
            st.caption("No AI labels available yet.")

audit=data.get("source_url_audit",{})
st.subheader("Human evaluation")
human=data.get("human_annotation",{})
ha,hb=st.columns(2)
ha.metric("Human-labelled records",human.get("labelled_records",0))
hb.metric("Blind holdout records matched",human.get("by_split",{}).get("holdout",0))
holdout=human.get("holdout_evaluation",{})
if holdout.get("matched_items"):
    st.caption("Holdout-only diagnostic. Scores are shown per field; this small sample is not a production accuracy estimate.")
    st.dataframe(pd.DataFrame([{
        "Field":field.replace("_"," ").title(),
        "n":metrics.get("n",0),
        "Agreement":metrics.get("agreement"),
        "Macro F1":metrics.get("macro_f1"),
    } for field,metrics in holdout.get("fields",{}).items()]),use_container_width=True,hide_index=True)
else:
    st.caption("No independently human-labelled holdout results have been imported yet. No accuracy claim is made.")

st.subheader("Source-link quality check")
st.write(f"Checked {audit.get('sampled_records',0)} deterministic sample URLs. This is a reachability check, not proof of source authorship.")
if audit.get("by_source"):
    st.dataframe(pd.DataFrame([{"Source":k,"Results":str(v)} for k,v in audit["by_source"].items()]),use_container_width=True,hide_index=True)

st.subheader("Limitations")
for item in data.get("limitations",[]): st.markdown(f"- {item}")
st.caption(f"Aggregate export generated: {data.get('generated_at','not available')}")
st.caption("Independent research prototype · Not affiliated with or endorsed by Urban Company · No raw review text, usernames, or customer identifiers are displayed.")
