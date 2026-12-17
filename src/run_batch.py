import csv
import time
from google.genai import errors
from src.classifier import classify, ClassificationError
from pathlib import Path

OUT_PATH = Path("results/predictions_v2.csv")

RPM = 5  
FIELDNAMES = ["id", "pred_category", "pred_priority", "pred_team", "status", "base_priority", "has_deadline", "reasoning", "error"]

done_ids = set()
if OUT_PATH.exists():
    with open(OUT_PATH, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["status"] == "ok":
                done_ids.add(row["id"])
print(f"Already done: {len(done_ids)}")

is_new = not OUT_PATH.exists() or OUT_PATH.stat().st_size == 0



with open("data/tickets.csv", newline="", encoding="utf-8") as f_in, \
     open(OUT_PATH, "a", newline="", encoding="utf-8") as f_out:

    reader = csv.DictReader(f_in)
    writer = csv.DictWriter(f_out, fieldnames=FIELDNAMES)
    if is_new:
        writer.writeheader()

    for row in reader:
        if row["id"] in done_ids:
            continue           

        vip = row["vip"].strip().lower() == "yes"
        try:
            label = classify(row["text"], row["requester_dept"], vip)
            writer.writerow({
                "id": row["id"],
                "pred_category": label.category,
                "pred_priority": label.priority,
                "base_priority": label.base_priority,
                "has_deadline": label.has_deadline,
                "pred_team": label.team,
                "reasoning":label.reasoning,
                "status": "ok",
                "error": "",
            })
            print(row["id"], "ok")
        except (ClassificationError, errors.APIError) as e:
            writer.writerow({
                "id": row["id"],
                "pred_category": "",
                "pred_priority": "",
                "pred_team": "",
                "status": "failed",
                "error": str(e),
            })
            print(row["id"], "failed", repr(e.__cause__ or e))
        time.sleep(1)