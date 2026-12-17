# IT Ticket Sorter

Classifies free-text IT support tickets into **category, priority (P1–P4) and team** using an LLM (Gemini) with structured output, and measures how accurate it is against hand-labelled data.

**Status: work in progress**

- [x] M1 part 1: labelling guide and 50 unlabelled tickets (#1)
- [x] M1 part 2: hand-label the tickets (#1)
- [x] M2: classifier with a Pydantic schema, structured output and retry (#2)
- [x] M3: CLI (#3)
- [ ] M4: evaluation: per-field accuracy, confusion matrix, zero-shot vs few-shot (#4)
- [ ] M5: FastAPI `POST /classify`, tests and final README (#5)

## Data
50 tickets were synthetically generated with Claude, then hand-labelled by me against the [labelling guide](docs/labelling-guide.md): 7 categories, P1–P4 by impact × workaround, and tie-break rules. The labels are human-made on purpose, so the eval doesn't grade AI against AI.

## Evaluation

Model: gemini-4-hydrogen, temperature 0. Labels are mine, written against `docs/labelling-guide.md` before running the model.

| Test set | Prompt | Category | Priority | Team |
|---|---|---|---|---|
| Easy (50 synthetic, clear-cut) | v1 | 100% | 92% | 100% |
| Easy | v2 | 100% | 94% | 100% |
| Hard (15 hand-written: vague, multi-issue, Hebrew, not IT) | v1 | 80% | 73% | 80% |
| Hard | v2 | 93% | 80% | 93% |
| Hard | v2, 2 ambiguous labels fixed | 93% | 93% | 93% |

v2 changes: added the "Not IT" category, computed team from category in code, and clarified that the model sets priority before the VIP and deadline rules are applied.

### What the eval found
- **Hidden security in Hebrew (H011):** a repeated "reset password" pop-up is labelled Security. The model sees a normal password issue. This is still open.
- **Gaps in the guide:** for H008 and H010 the model read "one user fully blocked" as P2 before VIP. That was a fair reading, so I relabelled. T026 is labelled P2, but it matches H004, which I labelled P3, so the label is inconsistent.
- The easy set is synthetic and clear-cut, so the hard set is the more honest number. It has only 15 tickets, and I tuned the prompt on it.

## Setup
    git clone https://github.com/rayakheraldine/it-ticket-sorter.git
    cd it-ticket-sorter
    cp .env.example .env   # add your Gemini API key
