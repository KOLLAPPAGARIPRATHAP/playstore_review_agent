# topic_manager.py
import json
import os
from difflib import SequenceMatcher
from typing import Tuple, Dict

DEFAULT_TAXONOMY = {
    "Delivery partner rude": {"desc": "Rude or impolite behaviour by delivery person"},
    "Delivery late": {"desc": "Deliveries delayed beyond expected time"},
    "Food stale/cold": {"desc": "Food arrived cold or stale"},
    "Maps/location problems": {"desc": "Address or maps issues causing wrong delivery"},
    "Instamart / Grocery requests": {"desc": "Instamart/grocery related requests"},
    "Bring back 10 minute bolt delivery": {"desc": "Requests for 10-min delivery feature"},
    "App crashes or errors": {"desc": "App crashes, login errors, payment errors"},
    "Missing items / wrong order": {"desc": "Order missing items or wrong items delivered"},
    "Payment issues": {"desc": "Payment, refunds, cancellations"}
}

def load_taxonomy(path: str = "taxonomy.json") -> Dict[str, dict]:
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    # write default taxonomy
    with open(path, "w", encoding="utf-8") as f:
        json.dump(DEFAULT_TAXONOMY, f, indent=2)
    return DEFAULT_TAXONOMY.copy()

def save_taxonomy(taxonomy: Dict[str, dict], path: str = "taxonomy.json"):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(taxonomy, f, indent=2, ensure_ascii=False)

def similarity(a: str, b: str) -> float:
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()

def find_best_match(candidate: str, taxonomy: Dict[str, dict]) -> Tuple[str, float]:
    best = None
    best_score = 0.0
    for t in taxonomy.keys():
        s = similarity(candidate, t)
        if s > best_score:
            best_score = s
            best = t
    return best, best_score

def add_topic_to_taxonomy(topic: str, path: str = "taxonomy.json"):
    taxonomy = load_taxonomy(path)
    if topic not in taxonomy:
        taxonomy[topic] = {"desc": "Auto-added", "examples": []}
        save_taxonomy(taxonomy, path)
