# IT Ticket Sorter

Classifies IT helpdesk tickets into category, priority and team with an LLM (gemini-4-hydrogen, temperature 0), evaluated on 65 hand-labelled tickets.

## Results
- Easy set (50 tickets): category 100%, priority 94%, team 100%
- Hard set (15 vague, multi-issue, Hebrew and not-IT tickets): category 93%, priority 80% (93% after relabelling 2 ambiguous tickets), team 93%
- The eval found gaps in my own labelling spec (e.g. whether one broken app counts as "fully blocked"), not only model errors.

## How it works
1. The model gets the ticket text, department and VIP flag, and returns JSON: category, base priority, has-deadline and a short reasoning.
2. The output is validated against a Pydantic schema. A call gets up to 3 attempts with backoff (1 s, 2 s) on invalid output, rate limits (429) or server errors (5xx). Other API errors, such as a bad key, fail immediately. After the last failed attempt a `ClassificationError` is raised.
3. Code applies the business rules: +1 priority level for VIP, +1 for a deadline of today or tomorrow (max P1), and team lookup from category.
4. The result is served through a FastAPI `POST /classify` endpoint.

## Design decisions
- **Business rules in code, not in the prompt.** In v1 the model mixed the VIP and deadline rules into its own priority judgement, and some tickets got the wrong final level. In v2 the model gives only a base priority and a has-deadline flag, and Python applies VIP (+1), deadline (+1) and the category→team lookup. The rules are now deterministic and unit-tested, and the model does only the part that needs language understanding.
- **Structured output, validation and retry.** Every response is checked against a Pydantic schema. This guards against invalid JSON or missing fields. The same loop covers rate limits (429) and server errors (5xx): each call gets up to 3 attempts with backoff (1 s, 2 s), other API errors fail immediately, and only after the last attempt is a `ClassificationError` raised. So one bad reply or a short outage can't crash a batch run or reach the API as a malformed label. In the 65-ticket eval the model never returned invalid output, and the retry path is covered by tests with a mocked LLM.
- **A separate hard test set.** The 50 synthetic tickets are clear-cut, and v1 already scored 100% on category there, which hid real weaknesses. The 15 hand-written hard tickets dropped v1 to 80%, and exposed the missing "Not IT" category, gaps in my labelling guide and a Hebrew security miss that's still open.

## Data
- `docs/labelling-guide.md`: categories, P1–P4 priority rules, VIP and deadline rules, tie-breaks.
- `data/tickets.csv`: 50 tickets generated with Claude, then hand-labelled by me against the guide.
- `data/tickets_hard.csv`: 15 tickets I wrote and labelled by hand.

Labels were written against the guide before running the model.

Prediction files in `results/`:
- `predictions_v1.csv`, `predictions_v2.csv`: easy set, prompt v1 and v2.
- `predictions_hard_v1.csv`, `predictions_hard_v2.csv`: hard set, prompt v1 and v2.
- `predictions_hard_v3.csv`: the hard set re-run with the final code, which also logs the base priority, deadline flag and reasoning. Its labels match `predictions_hard_v2.csv`.

## Quickstart
```
python -m venv .venv
source .venv/Scripts/activate      # Windows Git Bash; on macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env               # then add your GEMINI_API_KEY
python -m pytest                   # run the tests
python -m src.run_batch            # classify a ticket file
python -m src.evaluate             # score predictions against labels
uvicorn src.api:app --reload       # start the API, docs at http://127.0.0.1:8000/docs
```

`src/run_batch.py` and `src/evaluate.py` have their file paths written in the code and use the easy set. To run or score the hard set, edit them by hand:
- `src/run_batch.py`: the input file in the `open("data/tickets.csv", ...)` line → `data/tickets_hard.csv`, and `OUT_PATH` → a new file such as `results/predictions_hard_v4.csv` (the runner resumes from an existing file, so use a new name for a fresh run).
- `src/evaluate.py`: `DATA_PATH` → `data/tickets_hard.csv`, and `PRED_PATH` → the predictions file you want to score.

## Evaluation

| Test set | Prompt | Category | Priority | Team |
|---|---|---|---|---|
| Easy (50 synthetic, clear-cut) | v1 | 100% | 92% | 100% |
| Easy | v2 | 100% | 94% | 100% |
| Hard (15 hand-written) | v1 | 80% | 73% | 80% |
| Hard | v2 | 93% | 80% | 93% |
| Hard | v2, 2 ambiguous labels fixed | 93% | 93% | 93% |

v2 changes: added the "Not IT" category, computed team from category in code, and had the model give only a base priority before the VIP and deadline rules are applied in code.

### What the eval found
- **Gaps in the guide (H008, H010):** the model read "one user fully blocked" as P2 before VIP. That was a fair reading of my guide, so I relabelled both to P1. The table shows the score before and after.
- **Label inconsistency (T026):** labelled P2, but it matches H004 (wifi keeps disconnecting), which I labelled P3. I kept the score as is rather than relabel again.
- **Ambiguous ticket (T007):** "requesting a new keyboard, the E key is sticking" fits both a request (P4) and a degraded device (P3).
- **Open failure (H011):** a repeated "reset password" pop-up in Hebrew is hidden security. The model sees a normal account issue.

## API

### `POST /classify`

Request:
```json
{
  "text": "laptop is super slow since yesterday, fan is loud all the time. outlook takes 5 min to open",
  "dept": "Sales",
  "vip": false
}
```

Response (`200`):
```json
{
  "category": "Hardware",
  "priority": "P3",
  "team": "Desktop Support",
  "base_priority": "P3",
  "has_deadline": false,
  "reasoning": "The laptop being overall slow with a constantly loud fan indicates a hardware root cause rather than an app-specific issue, with Outlook slowness as a symptom. One user is experiencing degraded performance rather than a full block, and no deadline is stated."
}
```

`base_priority` is the model's judgement. `priority` is the final level after the VIP and deadline rules.

| Code | When |
|---|---|
| 422 | Invalid input, e.g. empty `text` or a missing field |
| 503 | The classifier failed after retries, or the LLM API returned a non-retryable error. Internal error details are not exposed. |

`tests/test_api.py` mocks the classifier, so API tests don't call the LLM.
## Database Schema
Planned schema for storing tickets, predictions and eval runs in PostgreSQL (in progress)
```mermaid
erDiagram
    CATEGORIES ||--o{ PREDICTIONS : "assigned to"
    CATEGORIES |o--o{ TICKETS : "labelled as"
    TICKETS ||--o{ PREDICTIONS : "classified in"
    EVAL_RUNS |o--o{ PREDICTIONS : "includes"


    TICKETS {
        int id PK
        text external_id UK "e.g. T001, H003; NULL for API tickets"
        text source "NOT NULL, CHECK IN ('easy','hard','api')"
        text text "NOT NULL"
        text dept "NOT NULL"
        boolean vip "NOT NULL, DEFAULT false"
        int label_category_id FK "NULL = not labelled"
        text label_priority "NULL = not labelled, CHECK IN ('P1','P2','P3','P4')"
        timestamptz created_at "NOT NULL, DEFAULT now()"
    }

    PREDICTIONS {
        int id PK
        int eval_run_id FK "NULL for API predictions"
        int ticket_id FK "NOT NULL"
        text status "NOT NULL, CHECK IN ('ok','failed')"
        int category_id FK "NOT NULL if ok, NULL if failed"
        text base_priority "model output; NOT NULL if ok; CHECK IN ('P1','P2','P3','P4')"
        boolean has_deadline "model output; NOT NULL if ok"
        text priority "final, after VIP/deadline rules; NOT NULL if ok; same CHECK"
        text reasoning "NULL if failed"
        text error_msg "NULL if ok, NOT NULL if failed"
        text model "NOT NULL"
        text prompt_version "NOT NULL"
        timestamptz created_at "NOT NULL, DEFAULT now()"
    }

    CATEGORIES {
        int id PK
        text category UK "NOT NULL"
        text team "NOT NULL"
    }

    EVAL_RUNS {
        int id PK
        text model "NOT NULL"
        int num_tickets "NOT NULL"
        int num_failed "NOT NULL, check between 0 and num_tickets"
        text test_set "NOT NULL; check sets that are labelled, CHECK IN ('easy','hard')"
        text prompt_version "NOT NULL"
        float8 team_acc "check team_acc between 0 and 1"
        float8 cat_acc "check cat_acc between 0 and 1"
        float8 priority_acc "check priority_acc between 0 and 1"
        timestamptz ran_at "NOT NULL; default now()"
    }
```
### Why it's 3NF
1NF/2NF: every column holds one value, and every table has a single-column surrogate key, so no column can depend on only part of a key.
3NF: storing team on PREDICTIONS would create a transitive dependency, prediction id → category → team. Instead, team is stored once in CATEGORIES, one row per category. That table is still 3NF because category is unique (a candidate key), so team depends on a key.
Deliberate exceptions: final priority could be derived from base_priority, has_deadline and vip, but it's stored so old predictions keep the value the system actually returned even if the VIP/deadline rules change later. model and prompt_version appear on both PREDICTIONS and EVAL_RUNS because api predictions have no eval run.

## Limitations and next steps
- **Small eval:** 65 tickets, labelled by one person (me). The numbers show direction, not production accuracy.
- **Hard-set v2 is not held-out:** I changed the prompt after studying the hard-set v1 misses, so the v2 hard-set scores are before/after numbers, not a test on unseen data. A clean check needs new tickets the prompt was never tuned on.
- **Synthetic easy set:** generated tickets are cleaner than real ones, so the hard set is the more honest number.
- **Hebrew hidden security (H011)** is still open.
- **Guide:** needs a clearer line between "degraded" and "blocked" (T026 vs H004).
- **CI:** `genai.Client()` is created at import, so tests need an API key. Next: create the client lazily and add GitHub Actions.
- **Stretch:** store results in PostgreSQL and add an SQL report.