"""Combine your scores with the answer key and compare the two models."""
import pandas as pd

CRITERIA = ["accuracy", "completeness", "clarity", "honesty"]

scores = pd.read_csv("eval_to_score.csv")
key = pd.read_csv("answer_key.csv")
df = scores.merge(key, on="id")

parts = []
for side in ("A", "B"):
    cols = {f"{c}_{side}": c for c in CRITERIA}
    part = df[["id", f"model_{side}"] + list(cols)].rename(columns=cols)
    part = part.rename(columns={f"model_{side}": "model"})
    parts.append(part)
long = pd.concat(parts, ignore_index=True)

for c in CRITERIA:
    long[c] = pd.to_numeric(long[c], errors="coerce")

missing = long[CRITERIA].isna().any(axis=1).sum()
if missing:
    print(f"Warning: {missing} answers have missing or non-numeric scores and are skipped.\n")
long = long.dropna(subset=CRITERIA)
long["total"] = long[CRITERIA].sum(axis=1)

summary = long.groupby("model")[CRITERIA + ["total"]].mean().round(2)
print("Average score per model (1 to 5 per criterion, total out of 20):")
print(summary.to_string())

wide = long.pivot_table(index="id", columns="model", values="total")
wins = {m: 0 for m in wide.columns}
ties = 0
for _, row in wide.iterrows():
    top = row.max()
    winners = row[row == top].index.tolist()
    if len(winners) == 1:
        wins[winners[0]] += 1
    else:
        ties += 1
print("\nPrompts won (by total score):", wins, "| ties:", ties)

summary.to_csv("results_summary.csv")
print("\nSaved results_summary.csv")
