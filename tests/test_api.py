
import loans

def test_due_date():
    assert loans.due_date("2026-12-06") == "2026-12-20"

def calculate_fine(due_on, returned_on):
    late = days_late(due_on, returned_on)
    fine = late * FINE_PER_DAY

    if fine > MAX_FINE:
        fine = MAX_FINE

    return fine

def test_can_borrow():
    assert loans.can_borrow(2) is True
    assert loans.can_borrow(3) is False

def test_is_overdue():
    assert loans.is_overdue("2026-11-24", None, "2026-12-06") is True
    assert loans.is_overdue("2026-12-06", None, "2026-12-06") is False
def test_fine_maximum_limit():
    assert loans.calculate_fine("2026-10-01", "2026-11-25") == 100