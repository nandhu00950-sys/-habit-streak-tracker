import unittest
from datetime import date, timedelta
import streaks as s


def days(start, n, skip=()):
    return [start + timedelta(days=i) for i in range(n) if i not in skip]


class StreakTests(unittest.TestCase):
    def test_daily_current(self):
        today = date(2026, 12, 6)
        self.assertEqual(s.current_streak("daily", days(date(2026, 12, 1), 6), today), 6)

    def test_daily_grace_when_today_not_logged(self):
        today = date(2026, 12, 6)
        self.assertEqual(s.current_streak("daily", days(date(2026, 12, 1), 5), today), 5)

    def test_daily_broken_by_missed_day(self):
        today = date(2026, 12, 6)
        self.assertEqual(s.current_streak("daily", [date(2026, 12, 3), date(2026, 12, 4)], today), 0)

    def test_longest_with_gap(self):
        d = days(date(2026, 1, 1), 10, skip=(4,))
        self.assertEqual(s.longest_streak("daily", d), 5)

    def test_month_boundary(self):
        d = [date(2026, 11, 29), date(2026, 11, 30), date(2026, 12, 1)]
        self.assertEqual(s.longest_streak("daily", d), 3)

    def test_year_boundary(self):
        self.assertEqual(s.longest_streak("daily", [date(2026, 12, 31), date(2027, 1, 1)]), 2)

    def test_weekdays_skip_weekend(self):
        d = [date(2026, 12, 3), date(2026, 12, 4), date(2026, 12, 7)]  # Thu Fri Mon
        self.assertEqual(s.longest_streak("weekdays", d), 3)

    def test_weekdays_on_weekend_keeps_streak(self):
        d = [date(2026, 12, 3), date(2026, 12, 4)]
        self.assertEqual(s.current_streak("weekdays", d, date(2026, 12, 6)), 2)  # Sunday

    def test_weekdays_missed_friday_breaks(self):
        self.assertEqual(s.current_streak("weekdays", [date(2026, 12, 3)], date(2026, 12, 6)), 0)

    def test_weekly(self):
        d = [date(2026, 11, 18), date(2026, 11, 26), date(2026, 12, 2)]
        self.assertEqual(s.longest_streak("weekly", d), 3)
        self.assertEqual(s.current_streak("weekly", d, date(2026, 12, 6)), 3)

    def test_monthly_rate(self):
        d = days(date(2026, 12, 1), 3)
        self.assertEqual(s.monthly_rate("daily", d, 2026, 12, date(2026, 12, 1), date(2026, 12, 6)), (3, 6, 50.0))


if __name__ == "__main__":
    unittest.main()
