"""
Phase 1: Scrape Google Play Store reviews for Internshala and 2 competitors (Apna, Naukri).
Saves raw CSVs to data/raw/ for reproducible product teardown analysis.
"""

import os
from datetime import datetime, timedelta
import pandas as pd
from google_play_scraper import Sort, reviews

APPS = {
    "internshala": "com.internshala.app",
    "apna": "com.apnatime",
    "naukri": "naukriApp.appModules.login",
}

TARGET_COUNTS = {
    "internshala": 2500,
    "apna": 1200,
    "naukri": 1200,
}

OUTPUT_DIR = os.path.join("data", "raw")
os.makedirs(OUTPUT_DIR, exist_ok=True)


def scrape_app_reviews(app_name: str, app_id: str, target_count: int) -> pd.DataFrame:
    print(f"\n--- Scraping {app_name} ({app_id}) | target={target_count} ---")
    all_rows = []
    continuation_token = None
    cutoff_date = datetime.now() - timedelta(days=365)

    while len(all_rows) < target_count:
        batch_size = min(200, target_count - len(all_rows))
        result, continuation_token = reviews(
            app_id,
            lang="en",
            country="in",
            sort=Sort.NEWEST,
            count=batch_size,
            continuation_token=continuation_token,
        )
        if not result:
            break
        all_rows.extend(result)
        oldest_in_batch = result[-1]["at"]
        print(f"  Fetched {len(all_rows)} reviews (oldest so far: {oldest_in_batch.strftime('%Y-%m-%d')})")
        if continuation_token is None:
            break

    df = pd.DataFrame(all_rows)
    if df.empty:
        print(f"  WARNING: No reviews returned for {app_name}")
        return df

    keep_cols = [
        "reviewId",
        "userName",
        "content",
        "score",
        "thumbsUpCount",
        "reviewCreatedVersion",
        "at",
        "replyContent",
        "repliedAt",
    ]
    df = df[[c for c in keep_cols if c in df.columns]].copy()
    df["app"] = app_name
    df["at"] = pd.to_datetime(df["at"])
    df["in_last_12m"] = df["at"] >= cutoff_date

    out_path = os.path.join(OUTPUT_DIR, f"{app_name}_reviews_raw.csv")
    df.to_csv(out_path, index=False, encoding="utf-8-sig")
    print(
        f"  Saved {len(df)} reviews to {out_path} "
        f"({df['in_last_12m'].sum()} in last 12 months)"
    )
    return df


def main():
    summary = []
    for app_name, app_id in APPS.items():
        df = scrape_app_reviews(app_name, app_id, TARGET_COUNTS[app_name])
        if not df.empty:
            summary.append(
                {
                    "app": app_name,
                    "total_scraped": len(df),
                    "last_12m": int(df["in_last_12m"].sum()),
                    "avg_rating": round(df["score"].mean(), 2),
                    "pct_1_star": round((df["score"] == 1).mean() * 100, 1),
                    "min_date": df["at"].min().strftime("%Y-%m-%d"),
                    "max_date": df["at"].max().strftime("%Y-%m-%d"),
                }
            )
    summary_df = pd.DataFrame(summary)
    print("\n=== SCRAPE SUMMARY ===")
    print(summary_df.to_string(index=False))
    summary_df.to_csv(os.path.join(OUTPUT_DIR, "scrape_summary.csv"), index=False)


if __name__ == "__main__":
    main()
