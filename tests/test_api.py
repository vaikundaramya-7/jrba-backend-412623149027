
import loans
def test_due_date():
    assert loans.due_date("2026-12-06") == "2026-12-20"
def test_calculate_fine():
    assert loans.calculate_fine("2026-11-03", "2026-11-08") == 10
def test_can_borrow():
    assert loans.can_borrow(2) is True
    assert loans.can_borrow(3) is False
def test_is_overdue():
    assert loans.is_overdue("2026-11-24", None, "2026-12-06") is True
    assert loans.is_overdue("2026-12-06", None, "2026-12-06") is False
def test_fine_maximum_limit():
    assert loans.calculate_fine("2026-10-01", "2026-11-25") == 100
def test_maximum_active_loans():
    assert loans.can_borrow(0) is True
    assert loans.can_borrow(2) is True
    assert loans.can_borrow(3) is False
    assert loans.can_borrow(4) is False
