"""Run every prompt through two local models and prepare a blind scoring sheet.

Responses are randomly labelled A and B so you do not know which model wrote
which answer while you score. The key is saved separately in answer_key.csv.
"""
import csv
import random

import ollama

MODELS = ["llama3.2", "qwen2.5:3b"]  # change the second model if the name is not available
SEED = 42
CRITERIA = ["accuracy", "completeness", "clarity", "honesty"]


def ask(model, prompt):
    reply = ollama.chat(model=model, messages=[{"role": "user", "content": prompt}])
    return reply["message"]["content"].strip()


def main():
    random.seed(SEED)
    with open("prompts.csv", newline="", encoding="utf-8") as f:
        prompts = list(csv.DictReader(f))

    score_fields = ["id", "category", "prompt", "response_A", "response_B"]
    for side in ("A", "B"):
        score_fields += [f"{c}_{side}" for c in CRITERIA]
    score_fields.append("notes")

    score_rows, key_rows = [], []
    for row in prompts:
        order = random.sample(MODELS, 2)  # order[0] becomes A, order[1] becomes B
        print(f"Prompt {row['id']}: asking {order[0]} and {order[1]} ...")
        answers = {m: ask(m, row["prompt"]) for m in order}

        out = {"id": row["id"], "category": row["category"], "prompt": row["prompt"],
               "response_A": answers[order[0]], "response_B": answers[order[1]]}
        for side in ("A", "B"):
            for c in CRITERIA:
                out[f"{c}_{side}"] = ""
        out["notes"] = ""
        score_rows.append(out)
        key_rows.append({"id": row["id"], "model_A": order[0], "model_B": order[1]})

    with open("eval_to_score.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=score_fields)
        writer.writeheader()
        writer.writerows(score_rows)

    with open("answer_key.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["id", "model_A", "model_B"])
        writer.writeheader()
        writer.writerows(key_rows)

    print("Done. Score eval_to_score.csv (1 to 5 per criterion), then run summarize_scores.py")


if __name__ == "__main__":
    main()
