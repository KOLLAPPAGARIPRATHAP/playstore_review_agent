# agents/normalizer_agent.py
from typing import Tuple, Dict
from topic_manager import load_taxonomy, save_taxonomy, find_best_match, add_topic_to_taxonomy
from llm_client import ask_llm
import json

taxonomy_file = "taxonomy.json"
taxonomy = load_taxonomy(taxonomy_file)


def normalize_topic(candidate_topic: str) -> Tuple[str, bool]:
    """
    Normalize candidate_topic to a canonical topic.
    Returns (canonical_topic, is_new)
    Strategy:
    1. Try to match existing taxonomy using simple similarity (topic_manager.find_best_match)
    2. If no match > threshold, ask LLM to propose canonical topic (and classification)
    3. If LLM suggests new canonical, add to taxonomy (auto-discover)
    """
    candidate_topic = candidate_topic.strip()
    if not candidate_topic:
        return ("Unknown", False)

    # 1. try local matching
    best, score = find_best_match(candidate_topic, taxonomy)
    if best and score >= 0.78:
        return best, False

    # 2. ask LLM for normalization suggestion
    prompt = (
        "You are an assistant that maps short user complaint phrases to a canonical topic label.\n"
        "Given this candidate topic or short phrase, return a single short canonical label (no JSON):\n\n"
        f"Phrase: \"{candidate_topic}\"\n\n"
        "If this is a new meaningful topic, return a concise canonical label. Otherwise return the best existing label from typical app review taxonomies (like 'Delivery partner rude', 'Food stale', 'Delivery late', 'Maps/location problems')."
    )
    llm_out = ask_llm(prompt)
    if llm_out:
        canon = llm_out.split("\n")[0].strip().strip('"')
        # basic cleaning
        if len(canon) > 0:
            # Check again against taxonomy to avoid near-duplicates
            best2, score2 = find_best_match(canon, taxonomy)
            if score2 >= 0.85:
                return best2, False
            else:
                # treat as new topic and add
                add_topic_to_taxonomy(canon, taxonomy_file)
                taxonomy[canon] = {"source": "llm", "examples": [candidate_topic]}
                return canon, True

    # 3. fallback: create normalized lowercase cleaned label
    cleaned = candidate_topic.title()
    add_topic_to_taxonomy(cleaned, taxonomy_file)
    taxonomy[cleaned] = {"source": "heuristic", "examples": [candidate_topic]}
    return cleaned, True
