
# Bug Fix Report – Kalvi Reading Room

| # | Function | What goes wrong | Cause in the code | Fix | How I found it |
|---|---|---|---|---|---|
| 1 | due_date() | Books get an incorrect due date one day early. | Used LOAN_DAYS - 1. | Added the full 14 days. | Tested the expected due date. |
| 2 | days_late() | Late days are calculated incorrectly. | Subtracted the return date from the due date. | Changed the calculation to returned date minus due date. | Tested a book returned five days late. |
| 3 | calculate_fine() | Fine can exceed the maximum limit. | Compared late days with MAX_FINE instead of comparing the fine amount. | Compare fine with MAX_FINE and cap it at ₹100. | Tested a return more than 50 days late. |
| 4 | can_borrow() | Members can exceed the three-active-loan limit. | Used <= instead of <. | Changed the condition to active_loans < MAX_ACTIVE_LOANS. | Tested borrowing with three active loans. |
| 5 | is_overdue() | Date comparison can fail because a string is compared with a date object. | The due date was not converted into a date object. | Converted due_on using date.fromisoformat(). | Tested overdue and same-day due dates. |
| 6 | member_summary() | Total fine calculation fails. | Used the incorrect dictionary key "fines". | Changed it to the correct key "fine". | Tested member summary using sample loan records. |
