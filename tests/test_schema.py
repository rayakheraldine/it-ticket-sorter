import csv
from pathlib import Path

import pytest
from src.schema import TicketLabel
from pydantic import ValidationError

TICKETS_CSV = Path(__file__).resolve().parent.parent / "data" / "tickets.csv"


def _load_rows():
    with TICKETS_CSV.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


ROWS = _load_rows()


def test_tickets_csv_not_empty():
    assert ROWS, f"no rows read from {TICKETS_CSV}"


@pytest.mark.parametrize("row", ROWS, ids=[r["id"] for r in ROWS])
def test_every_csv_row_fits_schema(row):
    # No stripping: a stray space or different spelling should fail here,
    # not silently mis-score during the eval.
    TicketLabel(category=row["category"], priority=row["priority"], team=row["team"])


def test_ticket_label_valid():
    label = TicketLabel(category="Hardware", priority="P2", team="Desktop Support")
    assert label.category == "Hardware"
    assert label.priority == "P2"
    assert label.team == "Desktop Support"


def test_ticket_label_invalid():
    with pytest.raises(ValidationError):
        TicketLabel(category="Printer", priority="P2", team="Desktop Support")
        TicketLabel(category="Hardware", priority="High", team="Desktop Support")
