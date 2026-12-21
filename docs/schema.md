# Database Schema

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
