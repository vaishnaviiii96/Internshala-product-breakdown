"""
Phase 2: Build a structured codebook of user-pain themes and tag Internshala, Apna, and Naukri reviews.
Outputs:
  - data/processed/internshala_tagged.csv (all 2,600 reviews with theme tags)
  - data/processed/competitors_tagged.csv (Apna + Naukri tagged with same codebook)
  - data/processed/internshala_500_audit_sample.csv (stratified 500-review sample for manual verification)
"""

import os
import re
import pandas as pd

RAW_DIR = os.path.join("data", "raw")
OUT_DIR = os.path.join("data", "processed")
os.makedirs(OUT_DIR, exist_ok=True)

# Mutually-prioritized theme codebook (multi-label + primary_theme)
THEMES = {
    "fake_scam_listings": {
        "label": "Fake / Scam Listings & Unverified Employers",
        "keywords": [
            r"\bfake\b", r"\bscam\b", r"\bfraud\b", r"\bcheat", r"\bmoney\b.*\bask",
            r"\bask.*\bmoney\b", r"\bdeposit\b", r"\bregistration fee\b", r"\bpay.*\binterview",
            r"\bspam\b.*\bcompan", r"\bmlm\b", r"\bnetwork marketing\b", r"\bwhatsapp\b.*\bgroup",
            r"\btelegram\b", r"\bunverified\b", r"\bbogus\b"
        ],
    },
    "ghosting_no_response": {
        "label": "Application Ghosting / Zero Employer Response",
        "keywords": [
            r"\bno response\b", r"\bno reply\b", r"\bnot responding\b", r"\bnever reply\b",
            r"\bghost", r"\bapplied\b.*\bmonth", r"\bapplied\b.*\bweek", r"\b100\b.*\bappl",
            r"\b50\b.*\bappl", r"\b0\b.*\breply", r"\bno update\b", r"\bunder review\b",
            r"\bnot even seen\b", r"\bnot viewed\b", r"\bshortlist", r"\bhire\b.*\bnever",
            r"\bno feedback\b", r"\bwaste of time\b.*\bapply", r"\bapply.*\bno\b.*\bcall"
        ],
    },
    "paid_courses_upsell": {
        "label": "Aggressive Paid Course / Training Upsells",
        "keywords": [
            r"\bcourse\b", r"\btraining\b", r"\bplacement guarantee\b", r"\bbootcamp\b",
            r"\bcertification\b", r"\bselling\b", r"\bpushing\b.*\bpaid\b", r"\bpaid\b.*\bprogram",
            r"\bwebinar\b", r"\bfee\b", r"\brefund\b", r"\bdeduct\b", r"\bcharged\b"
        ],
    },
    "app_bugs_login_crashes": {
        "label": "App Bugs, Crashes, Login & OTP Failures",
        "keywords": [
            r"\bcrash", r"\bbug\b", r"\bglitch", r"\berror\b", r"\blogin\b", r"\blog in\b",
            r"\botp\b", r"\bsign in\b", r"\bloading\b", r"\bslow\b", r"\bhang", r"\bfreeze",
            r"\bnot opening\b", r"\bnot working\b", r"\bserver\b", r"\bupdate\b.*\bworst",
            r"\bblank\b", r"\bforce close\b", r"\bresume\b.*\bupload", r"\bupload\b.*\bfail"
        ],
    },
    "notifications_spam": {
        "label": "Notification, Email & Call Spam",
        "keywords": [
            r"\bnotification", r"\bspam\b", r"\bemails?\b", r"\bcall\b.*\bannoy",
            r"\bunsubscribe\b", r"\btoo many\b.*\bmessage", r"\bmarketing\b", r"\bpromotional\b"
        ],
    },
    "poor_match_irrelevant": {
        "label": "Poor Job Matching & Irrelevant Listings",
        "keywords": [
            r"\birrelevant\b", r"\bunpaid\b", r"\blow stipend\b", r"\bno stipend\b",
            r"\bstipend\b", r"\bsalary\b", r"\bfilter\b", r"\blocation\b", r"\bremote\b",
            r"\bwork from home\b", r"\bfresher\b", r"\bexperience\b.*\brequire"
        ],
    },
    "customer_support": {
        "label": "Unresponsive Customer Support",
        "keywords": [
            r"\bsupport\b", r"\bcustomer care\b", r"\bhelp\b.*\bdesk", r"\bticket\b",
            r"\bno help\b", r"\bcomplaint\b", r"\bresolve\b"
        ],
    },
}

COMPILED = {
    k: [re.compile(pat, re.IGNORECASE) for pat in v["keywords"]]
    for k, v in THEMES.items()
}


def tag_text(text: str) -> list[str]:
    if not isinstance(text, str) or not text.strip():
        return []
    matched = []
    for theme_key, patterns in COMPILED.items():
        if any(p.search(text) for p in patterns):
            matched.append(theme_key)
    return matched


def process_df(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["matched_themes"] = df["content"].apply(tag_text)
    df["primary_theme"] = df["matched_themes"].apply(
        lambda x: x[0] if x else "other_or_generic"
    )
    df["num_themes"] = df["matched_themes"].apply(len)
    df["is_negative"] = df["score"] <= 2
    df["is_1_star"] = df["score"] == 1
    return df


def main():
    internshala = pd.read_csv(os.path.join(RAW_DIR, "internshala_reviews_raw.csv"))
    internshala = process_df(internshala)
    internshala.to_csv(os.path.join(OUT_DIR, "internshala_tagged.csv"), index=False, encoding="utf-8-sig")

    # Competitor tagging
    apna = process_df(pd.read_csv(os.path.join(RAW_DIR, "apna_reviews_raw.csv")))
    naukri = process_df(pd.read_csv(os.path.join(RAW_DIR, "naukri_reviews_raw.csv")))
    comp = pd.concat([apna, naukri], ignore_index=True)
    comp.to_csv(os.path.join(OUT_DIR, "competitors_tagged.csv"), index=False, encoding="utf-8-sig")

    # Stratified 500-review audit sample (300 negative, 200 positive/neutral)
    neg = internshala[internshala["is_negative"]]
    pos = internshala[~internshala["is_negative"]]
    audit_neg = neg.sample(n=min(300, len(neg)), random_state=42)
    audit_pos = pos.sample(n=min(200, len(pos)), random_state=42)
    audit = pd.concat([audit_neg, audit_pos], ignore_index=True)[
        ["reviewId", "score", "at", "reviewCreatedVersion", "content", "primary_theme", "matched_themes"]
    ]
    audit.to_csv(os.path.join(OUT_DIR, "internshala_500_audit_sample.csv"), index=False, encoding="utf-8-sig")

    # Print quick breakdown of negative reviews
    neg_total = len(neg)
    print(f"Internshala total: {len(internshala)} | Negative (1-2 star): {neg_total} ({neg_total/len(internshala)*100:.1f}%)")
    print("\n--- Negative Review Theme Breakdown (Multi-label % of 1-2 star reviews) ---")
    for k, v in THEMES.items():
        cnt = neg["matched_themes"].apply(lambda x: k in x).sum()
        print(f"  {v['label']:<48} {cnt:4d} ({cnt/neg_total*100:5.1f}%)")


if __name__ == "__main__":
    main()
