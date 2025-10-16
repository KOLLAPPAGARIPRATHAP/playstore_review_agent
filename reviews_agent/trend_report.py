# trend_report.py
from data_pipeline import load_daily_batch, list_available_dates
from agents.extractor_agent import extract_from_review
from agents.normalizer_agent import normalize_topic
from agents.reporter_agent import aggregate_by_date, df_to_dict_for_api
from datetime import datetime, timedelta
import os

def build_report_for_target_date(target_date: str = None, window_days: int = 30, app_name: str = "default"):
    """
    target_date: "YYYY-MM-DD" string. If None, pick the latest date available in data/.
    Returns the aggregated DataFrame (report) and list of processed records.
    """
    dates = list_available_dates(app_name)
    if not dates:
        return None, []

    if target_date is None:
        target_date = dates[-1]  # latest available

    # build list of window dates (T-window+1 .. T)
    T = datetime.strptime(target_date, "%Y-%m-%d")
    window = [(T - timedelta(days=i)).strftime("%Y-%m-%d") for i in reversed(range(window_days))]

    processed = []
    for d in window:
        batch = load_daily_batch(d, app_name)
        # batch expected list of {"user":..., "rating":..., "review": "..."}
        for item in batch:
            review_text = item.get("review") or item.get("text") or ""
            if not review_text:
                continue
            extracted = extract_from_review(review_text)
            topic_candidate = extracted.get("topic", "")
            canonical, is_new = normalize_topic(topic_candidate)
            processed.append({"date": d, "topic": canonical, "type": extracted.get("type", "feedback"), "raw": review_text})

    df = aggregate_by_date(processed, days_window=window_days)
    return df, processed


def build_report_for_date_range(from_date_str: str, to_date_str: str, app_name: str = "default"):
    """
    Build a report for a specific date range
    from_date_str: "YYYY-MM-DD" string for start date
    to_date_str: "YYYY-MM-DD" string for end date
    Returns the aggregated DataFrame (report) and list of processed records.
    """
    dates = list_available_dates(app_name)
    if not dates:
        return None, []

    # Convert string dates to datetime objects
    from_date = datetime.strptime(from_date_str, "%Y-%m-%d")
    to_date = datetime.strptime(to_date_str, "%Y-%m-%d")
    
    # Create list of dates in the range
    date_range = []
    current_date = from_date
    while current_date <= to_date:
        date_str = current_date.strftime("%Y-%m-%d")
        if date_str in dates:  # Only include dates that have available data
            date_range.append(date_str)
        current_date += timedelta(days=1)

    processed = []
    for d in date_range:
        batch = load_daily_batch(d, app_name)
        # batch expected list of {"user":..., "rating":..., "review": "..."}
        for item in batch:
            review_text = item.get("review") or item.get("text") or ""
            if not review_text:
                continue
            extracted = extract_from_review(review_text)
            topic_candidate = extracted.get("topic", "")
            canonical, is_new = normalize_topic(topic_candidate)
            processed.append({"date": d, "topic": canonical, "type": extracted.get("type", "feedback"), "raw": review_text})

    # Use the new aggregate_by_date_range_pivot function
    from agents.reporter_agent import aggregate_by_date_range_pivot as aggregate_range
    df = aggregate_range(processed, from_date_str, to_date_str)
    return df, processed

def build_report_api(target_date=None):
    df, processed = build_report_for_target_date(target_date)
    if df is None:
        return {"error": "no data found"}
    return df_to_dict_for_api(df)
