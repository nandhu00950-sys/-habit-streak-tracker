"""Pure date/streak logic (no I/O). Frequencies: daily, weekdays, weekly."""
from datetime import date, timedelta
import calendar

FREQUENCIES = ("daily", "weekdays", "weekly")


def is_required(freq: str, d: date) -> bool:
    """Is a check-in expected/counted on this date?"""
    return d.weekday() < 5 if freq == "weekdays" else True


def period_index(freq: str, d: date) -> int:
    """Map a date to an integer so that consecutive periods differ by exactly 1.
    daily -> day number; weekdays -> weekday number (Fri->Mon is +1);
    weekly -> ISO-week number (Monday based)."""
    monday = d - timedelta(days=d.weekday())
    if freq == "weekly":
        return monday.toordinal() // 7
    if freq == "weekdays":
        return (monday.toordinal() // 7) * 5 + d.weekday()
    return d.toordinal()


def _periods(freq, dates):
    return {period_index(freq, d) for d in dates if is_required(freq, d)}


def current_streak(freq, dates, today):
    S = _periods(freq, dates)
    cur = period_index(freq, today if is_required(freq, today) else
                       today - timedelta(days=today.weekday() - 4))  # last Friday
    still_open = is_required(freq, today)  # today's period can still be completed
    if cur in S:
        p = cur
    elif still_open:
        p = cur - 1  # grace: today not logged yet, streak not broken until it ends
    else:
        return 0
    n = 0
    while p in S:
        n += 1
        p -= 1
    return n


def longest_streak(freq, dates):
    best = run = 0
    prev = None
    for p in sorted(_periods(freq, dates)):
        run = run + 1 if prev is not None and p == prev + 1 else 1
        best = max(best, run)
        prev = p
    return best


def monthly_rate(freq, dates, year, month, created, today):
    """Completed periods / expected periods inside the month (clipped to
    the habit's creation date and today). Returns (done, expected, percent)."""
    first = date(year, month, 1)
    last = date(year, month, calendar.monthrange(year, month)[1])
    start, end = max(first, created), min(last, today)
    if start > end:
        return 0, 0, 0.0
    expected = {period_index(freq, start + timedelta(days=i))
                for i in range((end - start).days + 1)
                if is_required(freq, start + timedelta(days=i))}
    done = expected & _periods(freq, dates)
    pct = 100.0 * len(done) / len(expected) if expected else 0.0
    return len(done), len(expected), round(pct, 1)
