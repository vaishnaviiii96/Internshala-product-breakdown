"""
Phase 3: Size the problems, compute severity & competitor benchmarks, and generate publication-grade charts.
Outputs:
  - charts/01_top_problems_ranked.png
  - charts/02_competitor_benchmark.png
  - charts/03_monthly_trend.png
  - data/processed/theme_metrics_summary.csv
"""

import ast
import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid", font_scale=1.05)
os.makedirs("charts", exist_ok=True)
PROC_DIR = os.path.join("data", "processed")

THEME_LABELS = {
    "fake_scam_listings": "Fake / Scam Listings",
    "paid_courses_upsell": "Paid Course Upsells",
    "ghosting_no_response": "Application Ghosting",
    "notifications_spam": "Notification & Email Spam",
    "app_bugs_login_crashes": "App Bugs & Login Failures",
    "poor_match_irrelevant": "Poor Job Matching",
    "customer_support": "Unresponsive Support",
}


def load_tagged(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["matched_themes"] = df["matched_themes"].apply(
        lambda x: ast.literal_eval(x) if isinstance(x, str) else []
    )
    df["at"] = pd.to_datetime(df["at"])
    return df


def main():
    df = load_tagged(os.path.join(PROC_DIR, "internshala_tagged.csv"))
    comp = load_tagged(os.path.join(PROC_DIR, "competitors_tagged.csv"))
    neg = df[df["is_negative"]].copy()
    neg_total = len(neg)

    # 1. Theme metrics summary
    rows = []
    for k, label in THEME_LABELS.items():
        mask = neg["matched_themes"].apply(lambda x: k in x)
        cnt = int(mask.sum())
        one_star_pct = round((neg[mask]["score"] == 1).mean() * 100, 1) if cnt > 0 else 0.0
        avg_thumbs = round(neg[mask]["thumbsUpCount"].mean(), 1) if cnt > 0 else 0.0
        rows.append(
            {
                "theme_key": k,
                "theme_label": label,
                "neg_count": cnt,
                "pct_of_negative": round(cnt / neg_total * 100, 1),
                "pct_1_star_within_theme": one_star_pct,
                "avg_helpful_votes": avg_thumbs,
            }
        )
    summary_df = pd.DataFrame(rows).sort_values("pct_of_negative", ascending=False)
    summary_df.to_csv(os.path.join(PROC_DIR, "theme_metrics_summary.csv"), index=False)
    print("=== THEME METRICS SUMMARY ===")
    print(summary_df.to_string(index=False))

    # Chart 1: Top 5 Problems Ranked
    top5 = summary_df.head(5).sort_values("pct_of_negative", ascending=True)
    fig, ax = plt.subplots(figsize=(9, 4.8))
    colors = ["#94a3b8", "#64748b", "#475569", "#f97316", "#dc2626"]
    bars = ax.barh(top5["theme_label"], top5["pct_of_negative"], color=colors, height=0.6)
    for bar, (_, row) in zip(bars, top5.iterrows()):
        ax.text(
            bar.get_width() + 0.5,
            bar.get_y() + bar.get_height() / 2,
            f"{row['pct_of_negative']}%  (n={row['neg_count']}, {row['pct_1_star_within_theme']}% 1★)",
            va="center",
            fontsize=9.5,
            fontweight="bold",
            color="#1e293b",
        )
    ax.set_xlim(0, max(top5["pct_of_negative"]) + 10)
    ax.set_xlabel("% of Negative Reviews (1–2 Stars, n=483)")
    ax.set_title("Internshala: Top 5 User Pain Points by Frequency & 1-Star Severity", fontweight="bold", pad=12)
    sns.despine(left=True, bottom=True)
    plt.tight_layout()
    plt.savefig("charts/01_top_problems_ranked.png", dpi=200)
    plt.close()

    # Chart 2: Competitor Benchmark (1-star rate & Fake/Scam share)
    all_apps = pd.concat([df, comp], ignore_index=True)
    bench_rows = []
    for app_name, g in all_apps.groupby("app"):
        g_neg = g[g["is_negative"]]
        scam_pct = (
            round(g_neg["matched_themes"].apply(lambda x: "fake_scam_listings" in x).mean() * 100, 1)
            if len(g_neg) > 0
            else 0.0
        )
        bench_rows.append(
            {
                "App": app_name.capitalize(),
                "1-Star Rate (%)": round((g["score"] == 1).mean() * 100, 1),
                "Fake/Scam Share of Neg (%)": scam_pct,
            }
        )
    bench_df = pd.DataFrame(bench_rows).melt(id_vars="App", var_name="Metric", value_name="Percentage")
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    sns.barplot(data=bench_df, x="App", y="Percentage", hue="Metric", palette=["#dc2626", "#f59e0b"], ax=ax)
    for container in ax.containers:
        ax.bar_label(container, fmt="%.1f%%", padding=3, fontsize=9, fontweight="bold")
    ax.set_ylim(0, max(bench_df["Percentage"]) + 6)
    ax.set_ylabel("Percentage (%)")
    ax.set_title("Competitor Benchmark: 1-Star Rate & Fake/Scam Complaint Share", fontweight="bold", pad=12)
    ax.legend(title="")
    sns.despine()
    plt.tight_layout()
    plt.savefig("charts/02_competitor_benchmark.png", dpi=200)
    plt.close()

    # Chart 3: Monthly Negative Review Rate Trend (Internshala)
    df["month"] = df["at"].dt.to_period("M").astype(str)
    monthly = (
        df.groupby("month")
        .agg(total=("score", "count"), neg=("is_negative", "sum"))
        .reset_index()
    )
    monthly["neg_rate"] = (monthly["neg"] / monthly["total"] * 100).round(1)
    monthly = monthly[monthly["total"] >= 20].tail(15)

    fig, ax = plt.subplots(figsize=(9.5, 4.4))
    ax.plot(monthly["month"], monthly["neg_rate"], marker="o", linewidth=2.4, color="#dc2626")
    ax.fill_between(monthly["month"], monthly["neg_rate"], alpha=0.12, color="#dc2626")
    ax.set_ylabel("Negative Review Rate (% 1–2★)")
    ax.set_title("Internshala Monthly Negative Review Rate (Last 15 Months, n≥20/mo)", fontweight="bold", pad=12)
    plt.xticks(rotation=45, ha="right")
    sns.despine()
    plt.tight_layout()
    plt.savefig("charts/03_monthly_trend.png", dpi=200)
    plt.close()
    print("\nSaved 3 charts to charts/ successfully.")


if __name__ == "__main__":
    main()
