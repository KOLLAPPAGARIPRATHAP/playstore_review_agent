# agents/extractor_agent.py
from typing import Dict
from llm_client import ask_llm
import re

def extract_from_review(review_text: str) -> Dict[str, str]:
    """
    Return a dict: {"topic": <short topic string>, "type": <issue|request|feedback>, "raw": <original>}
    Uses LLM when available; fallback to rule-based heuristics.
    """
    review_text = review_text.strip()
    prompt = (
        "You are an assistant that extracts short canonical topics and labels from short app reviews.\n"
        "Output must be JSON with keys: topic, type (one of issue/request/feedback), note (optional short extra note).\n"
        "Example input: 'Delivery guy shouted at me, extremely rude' -> {\"topic\":\"Delivery partner rude\",\"type\":\"issue\"}\n\n"
        f"Review: \"{review_text}\"\n\nReturn only JSON."
    )
    llm_out = ask_llm(prompt)
    if llm_out:
        # try to parse JSON-like output robustly
        import json, re
        try:
            # extract JSON substring
            jmatch = re.search(r"\{.*\}", llm_out, flags=re.DOTALL)
            if jmatch:
                j = json.loads(jmatch.group(0))
                topic = j.get("topic") or j.get("label") or j.get("category") or ""
                ttype = j.get("type") or j.get("label_type") or ""
                return {"topic": topic.strip(), "type": ttype.strip(), "raw": review_text}
        except Exception:
            pass

    # Fallback heuristics (simple rules)
    lower = review_text.lower()
    # requests often contain "please", "bring", "add", "support", "would like"
    if any(w in lower for w in ["please", "pls", "bring back", "add", "would like", "want"]):
        ttype = "request"
    # issues: words like "late", "cold", "stale", "crash", "error", "rude", "missing"
    elif any(w in lower for w in ["late", "cold", "stale", "rude", "missing", "not delivered", "wrong order", "crash", "error", "fail"]):
        ttype = "issue"
    else:
        ttype = "feedback"

    # Short topic extraction via simple patterns
    if "rude" in lower or "shout" in lower or "impolite" in lower:
        topic = "Delivery partner rude"
    elif "cold" in lower or "stale" in lower or "spoiled" in lower or "not fresh" in lower:
        topic = "Food stale/cold"
    elif "late" in lower or "delayed" in lower or "took long" in lower:
        topic = "Delivery late"
    elif "maps" in lower or "address" in lower or "location" in lower:
        topic = "Maps/location problems"
    elif "instamart" in lower or "insta mart" in lower or "grocery" in lower:
        topic = "Instamart / Grocery requests"
    elif "10 minute" in lower or "10-min" in lower or "10 minute" in lower:
        topic = "Bring back 10 minute bolt delivery"
    else:
        # fallback: pick a short trigram from review or the first noun chunk (simple)
        topic = "General feedback"
    return {"topic": topic, "type": ttype, "raw": review_text}
