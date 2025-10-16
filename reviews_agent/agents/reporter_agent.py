# agents/reporter_agent.py
from collections import defaultdict
from typing import List, Dict
import pandas as pd
from datetime import datetime, timedelta

def aggregate_by_date(records: List[Dict], days_window: int = 30):
    """
    records: list of {"date": "YYYY-MM-DD", "topic": <canonical>, "type": ...}
    Returns a pandas DataFrame with rows=topics, cols=dates (T-days_window+1 .. T), cells=count
    """
    if not records:
        return pd.DataFrame()

    # determine max date
    dates = sorted({r["date"] for r in records})
    max_date = max(dates)
    # build window from max_date back days_window-1 days
    last = datetime.strptime(max_date, "%Y-%m-%d")
    date_list = [(last - timedelta(days=i)).strftime("%Y-%m-%d") for i in reversed(range(days_window))]
    counts = defaultdict(lambda: {d: 0 for d in date_list})

    for r in records:
        d = r["date"]
        if d in date_list:
            counts[r["topic"]][d] += 1

    df = pd.DataFrame.from_dict(counts, orient="index")
    # ensure columns order
    df = df.reindex(columns=date_list)
    df.index.name = "Topic"
    return df.reset_index()

def df_to_dict_for_api(df):
    """
    Convert dataframe to dict: {"topics":[...], "dates":[...], "matrix":[[...], ...]}
    """
    if df.empty:
        return {"topics": [], "dates": [], "matrix": []}
    dates = list(df.columns[1:])
    topics = list(df["Topic"])
    matrix = df[dates].fillna(0).astype(int).values.tolist()
    return {"topics": topics, "dates": dates, "matrix": matrix}


def aggregate_by_date_range(records: List[Dict], from_date_str: str, to_date_str: str):
    """
    Records: list of {"date": "YYYY-MM-DD", "topic": <canonical>, "type": ...}
    Returns a pandas DataFrame with rows=topics, cols=dates, cells=count
    """
    if not records:
        return pd.DataFrame()

    # Create list of dates in the range
    from_date = datetime.strptime(from_date_str, "%Y-%m-%d")
    to_date = datetime.strptime(to_date_str, "%Y-%m-%d")
    
    date_list = []
    current_date = from_date
    while current_date <= to_date:
        date_list.append(current_date.strftime("%Y-%m-%d"))
        current_date += timedelta(days=1)

    # Group records by topic and date
    topic_date_counts = defaultdict(lambda: {d: 0 for d in date_list})
    
    for r in records:
        d = r["date"]
        topic = r["topic"]
        if d in date_list:
            topic_date_counts[topic][d] += 1

    # Convert to DataFrame with topics as rows and dates as columns
    df = pd.DataFrame.from_dict(topic_date_counts, orient="index")
    
    # Ensure columns order matches date range
    df = df.reindex(columns=date_list)
    df.index.name = "Topic"
    
    # Reset index to make Topic a regular column
    df_reset = df.reset_index()
    
    # Convert the dataframe to have date columns with counts
    result_rows = []
    for _, row in df_reset.iterrows():
        topic = row['Topic']
        for date in date_list:
            count = row[date] if date in row else 0
            result_rows.append({
                "date": date,
                "topic": topic,
                "type": "feedback",  # We can enhance this later
                "count": int(count)
            })
    
    return pd.DataFrame(result_rows) if result_rows else pd.DataFrame(columns=["date", "topic", "type", "count"])


def aggregate_by_date_range_pivot(records: List[Dict], from_date_str: str, to_date_str: str):
    """
    Records: list of {"date": "YYYY-MM-DD", "topic": <canonical>, "type": ...}
    Returns a pandas DataFrame with rows=topics, cols=dates, cells=count (in pivot format)
    """
    if not records:
        return pd.DataFrame()

    # Create list of dates in the range
    from_date = datetime.strptime(from_date_str, "%Y-%m-%d")
    to_date = datetime.strptime(to_date_str, "%Y-%m-%d")
    
    date_list = []
    current_date = from_date
    while current_date <= to_date:
        date_str = current_date.strftime("%Y-%m-%d")
        date_list.append(date_str)
        current_date += timedelta(days=1)

    # Group records by topic and date
    topic_date_counts = defaultdict(lambda: {d: 0 for d in date_list})
    
    for r in records:
        d = r["date"]
        topic = r["topic"]
        if d in date_list:
            topic_date_counts[topic][d] += 1

    # Convert to DataFrame with topics as index and dates as columns
    df = pd.DataFrame.from_dict(topic_date_counts, orient="index")
    
    # Ensure columns order matches date range
    df = df.reindex(columns=date_list)
    df.index.name = "Topic"
    
    # Return the DataFrame in pivot format (topics as rows, dates as columns)
    return df.reset_index()
