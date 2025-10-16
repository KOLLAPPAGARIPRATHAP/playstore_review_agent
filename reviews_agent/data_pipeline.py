# data_pipeline.py
import os
import json
from typing import List
from datetime import datetime, timedelta

DATA_DIR = "data"

def get_app_data_dir(app_name: str) -> str:
    """Get the data directory for a specific app"""
    return f"{DATA_DIR}/{app_name.lower().replace(' ', '_')}"

def ensure_data_dir(app_name: str = None):
    """Ensure data directory exists, optionally for a specific app"""
    if app_name:
        app_dir = get_app_data_dir(app_name)
        if not os.path.exists(app_dir):
            os.makedirs(app_dir)
        return app_dir
    else:
        if not os.path.exists(DATA_DIR):
            os.makedirs(DATA_DIR)
        return DATA_DIR

def save_daily_batch(date_str: str, reviews: List[dict], app_name: str = "default"):
    """
    Save a batch for a date. reviews is a list of {"user":..., "rating":..., "review": "..."}
    """
    app_dir = ensure_data_dir(app_name)
    path = os.path.join(app_dir, f"{date_str}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(reviews, f, indent=2, ensure_ascii=False)


def load_daily_batch(date_str: str, app_name: str = "default") -> List[dict]:
    app_dir = get_app_data_dir(app_name)
    path = os.path.join(app_dir, f"{date_str}.json")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def list_available_dates(app_name: str = "default"):
    app_dir = ensure_data_dir(app_name)
    dates = []
    for fname in os.listdir(app_dir):
        if fname.endswith(".json"):
            dates.append(fname.replace(".json",""))
    return sorted(dates)
