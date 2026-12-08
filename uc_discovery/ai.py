import json
from datetime import datetime, timezone
from .config import AI_PROVIDER, AI_BASE_URL, AI_API_KEY, AI_MODEL
from .db import connect

PROMPT_VERSION = "uc-discovery-v1"
SYSTEM = """You are an evidence analyst for public home-services research in India.
Return only valid JSON. Do not infer facts not stated. Use unknown when unclear.
Classify the provided public post, not the author as a person. Never infer a 90-day repeat booking without explicit evidence.
Required keys: relevance (relevant|irrelevant|uncertain), first_hand (yes|no|unclear),
brand_context (urban_company|competitor|general_market|unclear), category, city,
journey_stage, need_or_trigger, planned_reactive_or_avoided, decision_factors,
expectation, outcome, friction_theme, alternative_or_workaround, repeat_evidence
(explicit_repeat|explicit_non_repeat|none), evidence_quote (exact substring, max 25 words),
confidence (low|medium|high), uncertainty_note.
Do not provide service recommendations or invent quotes."""
def classify(text: str) -> dict:
    if AI_PROVIDER in ("none",""):
        raise RuntimeError("AI is not configured. Set AI_PROVIDER, AI_BASE_URL, AI_API_KEY and AI_MODEL.")
    if not (AI_BASE_URL and AI_API_KEY and AI_MODEL):
        raise RuntimeError("AI provider configuration is incomplete.")
    try:
        from openai import OpenAI
    except ImportError as exc:
        raise RuntimeError('Install AI client with: pip install -e ".[ai]"') from exc
    client = OpenAI(base_url=AI_BASE_URL, api_key=AI_API_KEY)
    result = client.chat.completions.create(
      model=AI_MODEL, temperature=0,
      messages=[{"role":"system","content":SYSTEM},{"role":"user","content":text[:10000]}],
      response_format={"type":"json_object"})
    return json.loads(result.choices[0].message.content)

def analyse_pending(limit: int = 50) -> dict:
    conn=connect()
    rows=conn.execute("""SELECT e.id,e.text FROM evidence e LEFT JOIN ai_labels a ON a.evidence_id=e.id
      WHERE a.evidence_id IS NULL ORDER BY e.collected_at LIMIT ?""",(limit,)).fetchall()
    done=failed=0
    for row in rows:
      try:
        labels=classify(row["text"])
        quote=str(labels.get("evidence_quote",""))
        if quote and quote not in row["text"]:
            labels["evidence_quote_valid"]=False
            labels["evidence_quote"]=""
        else: labels["evidence_quote_valid"]=True
        conn.execute("INSERT OR REPLACE INTO ai_labels VALUES (?,?,?,?,?,?,?)",
          (row["id"],AI_PROVIDER,AI_MODEL,PROMPT_VERSION,json.dumps(labels,ensure_ascii=False),datetime.now(timezone.utc).isoformat(),""))
        done+=1
      except Exception as exc:
        conn.execute("INSERT OR REPLACE INTO ai_labels VALUES (?,?,?,?,?,?,?)",
          (row["id"],AI_PROVIDER,AI_MODEL,PROMPT_VERSION,"{}",datetime.now(timezone.utc).isoformat(),str(exc)))
        failed+=1
    conn.commit(); conn.close()
    return {"attempted":len(rows),"analysed":done,"failed":failed}
