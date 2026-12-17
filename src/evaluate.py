import csv 
from pathlib import Path

DATA_PATH=Path("data/tickets.csv")
PRED_PATH=Path("results/predictions_v2.csv")

with open(DATA_PATH, newline="", encoding="utf-8") as f:
    labels = {row["id"]: row for row in csv.DictReader(f)}

with open(PRED_PATH, newline="", encoding="utf-8") as f:
    preds = {row["id"]: row for row in csv.DictReader(f)}

print(len(labels), len(preds))   
ok_rows=0

for p in preds.values():
    if p["status"] == "ok":
        ok_rows+=1

cat_correct=0
pr_correct=0
t_correct=0

for tid, label in labels.items():
    pred = preds.get(tid)
    if pred is None or pred["status"] != "ok":
        continue                      
    if label["category"] == pred["pred_category"]:
        cat_correct += 1
    else:
        print(f"MISS {tid}: label={label['category']} pred={pred['pred_category']} "
            f"vip={label['vip']} | {label['text']}")
        
    if label["priority"] == pred["pred_priority"]:
        pr_correct += 1
    else:
        print(f"MISS {tid}: label={label['priority']} pred={pred['pred_priority']} "
            f"vip={label['vip']} | {label['text']}")
        
    if label["team"] == pred["pred_team"]:
        t_correct += 1
    else:
        print(f"MISS {tid}: label={label['team']} pred={pred['pred_team']} "
            f"vip={label['vip']} | {label['text']}")

print(f"category: {cat_correct}/{ok_rows} = {cat_correct/ok_rows:.0%}")
print(f"priority: {pr_correct}/{ok_rows} = {pr_correct/ok_rows:.0%}")
print(f"team: {t_correct}/{ok_rows} = {t_correct/ok_rows:.0%}")

    

