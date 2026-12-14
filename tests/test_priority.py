import pytest
from src.priority import apply_modifiers

@pytest.mark.parametrize("base, vip, has_deadline, expected", [
    ("P3", False, False, "P3"),   # no modifiers
    ("P3", True, False, "P2"),    # VIP only
    ("P3", False, True, "P2"),    # deadline only
    ("P3", True, True, "P1"),     # both modifiers
    ("P1", True, True, "P1"),     # cannot go below P1
    ("P2", True, True, "P1"),     # cannot go below P1
    ("P4", True, True, "P2"),     # cannot go below P1

])
def test_apply_modifiers(base, vip, has_deadline, expected):
    assert apply_modifiers(base, vip, has_deadline) == expected