# IT Ticket Sorter

Classifies free-text IT support tickets into **category, priority (P1–P4) and team** using an LLM (Gemini) with structured output, and measures how accurate it is against hand-labelled data.

**Status: work in progress**

- [x] M1 part 1: labelling guide and 50 unlabelled tickets (#1)
- [ ] M1 part 2: hand-label the tickets (#1)
- [ ] M2: classifier with a Pydantic schema, structured output and retry (#2)
- [ ] M3: CLI (#3)
- [ ] M4: evaluation: per-field accuracy, confusion matrix, zero-shot vs few-shot (#4)
- [ ] M5: FastAPI `POST /classify`, tests and final README (#5)

## Data
50 tickets were synthetically generated with Claude, then hand-labelled by me against the [labelling guide](docs/labelling-guide.md): 7 categories, P1–P4 by impact × workaround, and tie-break rules. The labels are human-made on purpose, so the eval doesn't grade AI against AI.

## Setup
    git clone https://github.com/rayakheraldine/it-ticket-sorter.git
    cd it-ticket-sorter
    cp .env.example .env   # add your Gemini API key
