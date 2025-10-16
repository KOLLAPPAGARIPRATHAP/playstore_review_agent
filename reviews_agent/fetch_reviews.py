import os
import json
import datetime
from google_play_scraper import reviews, Sort

# App IDs (you can change)
APP_ID = "in.swiggy.android"   # Swiggy
# APP_ID = "com.application.zomato"  # Zomato

# Data folder
DATA_DIR = "data"

# Ensure data folder exists
os.makedirs(DATA_DIR, exist_ok=True)

def fetch_reviews_for_date(date_str, app_id=APP_ID, lang="en", country="in"):
    """
    Fetch reviews from Google Play Store for a given date.
    Saves them as JSON in data/YYYY-MM-DD.json
    """
    print(f"Fetching reviews for {app_id} on {date_str}...")

    # Play Store doesn't allow exact per-day filters, 
    # so we'll fetch recent reviews & filter by date manually
    all_reviews, _ = reviews(
        app_id,
        lang=lang,
        country=country,
        sort=Sort.NEWEST,
        count=200,   # fetch 200 latest reviews per run (can adjust)
    )

    # Filter reviews for the specific date
    target_date = datetime.datetime.strptime(date_str, "%Y-%m-%d").date()
    filtered_reviews = []

    for r in all_reviews:
        review_date = r["at"].date()
        if review_date == target_date:
            filtered_reviews.append({
                "reviewId": r["reviewId"],
                "userName": r["userName"],
                "score": r["score"],
                "text": r["content"],
                "date": str(review_date)
            })

    # Save as daily JSON file
    output_path = os.path.join(DATA_DIR, f"{date_str}.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(filtered_reviews, f, ensure_ascii=False, indent=2)

    print(f"Saved {len(filtered_reviews)} reviews → {output_path}")


def backfill_reviews(start_date="2024-06-01", end_date=None):
    """
    Backfill reviews from start_date to end_date.
    Each day = one JSON file in /data/
    """
    if end_date is None:
        end_date = datetime.date.today().strftime("%Y-%m-%d")

    start = datetime.datetime.strptime(start_date, "%Y-%m-%d").date()
    end = datetime.datetime.strptime(end_date, "%Y-%m-%d").date()

    current = start
    while current <= end:
        date_str = current.strftime("%Y-%m-%d")
        fetch_reviews_for_date(date_str)
        current += datetime.timedelta(days=1)


if __name__ == "__main__":
    # Backfill from June 1, 2024 to today
    backfill_reviews("2024-06-01")
