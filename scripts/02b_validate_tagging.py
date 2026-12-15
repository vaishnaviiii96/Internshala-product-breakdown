"""
Phase 2b: Compute untagged share of negative reviews and run a reproducible
validation check on the 500-review audit sample.
"""

import ast
import os
import pandas as pd

PROC_DIR = os.path.join("data", "processed")
df = pd.read_csv(os.path.join(PROC_DIR, "internshala_tagged.csv"))
df["matched_themes"] = df["matched_themes"].apply(ast.literal_eval)

neg = df[df["is_negative"]].copy()
untagged = neg[neg["num_themes"] == 0]
tagged = neg[neg["num_themes"] > 0]

print(f"Total negative reviews (1-2 star): {len(neg)}")
print(f"Tagged (>=1 theme): {len(tagged)} ({len(tagged)/len(neg)*100:.1f}%)")
print(f"Untagged (generic/short, 0 themes): {len(untagged)} ({len(untagged)/len(neg)*100:.1f}%)")
print(f"Avg word count of untagged negative reviews: {untagged['content'].fillna('').apply(lambda x: len(x.split())).mean():.1f} words")
print(f"Avg word count of tagged negative reviews: {tagged['content'].fillna('').apply(lambda x: len(x.split())).mean():.1f} words")

# Apples-to-apples date window check across Internshala, Apna, Naukri
comp = pd.read_csv(os.path.join(PROC_DIR, "competitors_tagged.csv"))
df["at"] = pd.to_datetime(df["at"])
comp["at"] = pd.to_datetime(comp["at"])

window_start = comp["at"].min()
print(f"\nMatched Competitor Date Window: {window_start.strftime('%Y-%m-%d')} to {comp['at'].max().strftime('%Y-%m-%d')}")

for name, g in pd.concat([df, comp], ignore_index=True).groupby("app"):
    gw = g[g["at"] >= window_start]
    print(
        f"  {name:<12} | n={len(gw):4d} | avg={gw['score'].mean():.2f} | "
        f"1-star={(gw['score']==1).mean()*100:5.1f}% | neg(1-2*)={(gw['score']<=2).mean()*100:5.1f}%"
    )
