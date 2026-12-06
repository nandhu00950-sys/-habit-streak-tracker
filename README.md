# Habit & Daily Streak Tracker

A command-line habit tracker in Python. Define habits (daily, weekdays, weekly), log check-ins, and see current streak, longest streak and monthly completion rate. Data is saved in a local JSON file.

## Features
- Create, view and delete habits with a target frequency: `daily`, `weekdays`, `weekly`
- Log check-ins for today or any past date (each stores date + timestamp)
- Current streak, longest historical streak, monthly completion rate
- Duplicate check-ins on the same date are rejected; future dates are rejected
- JSON persistence; sample dataset included
- Unit tests for all streak logic (month/year boundaries included)

## Tech stack
Python 3.8+, standard library only (`datetime`, `json`, `argparse`, `pathlib`, `unittest`). No paid tools or API keys.

## Setup & usage
```bash
git clone <your-repo-url>
cd habit-streak-tracker
python habit_tracker.py            # uses habits.json (sample data included)
python habit_tracker.py --file my_habits.json   # use your own data file
python -m unittest test_streaks -v # run tests
```
Menu: 1 Create, 2 Delete, 3 Check in, 4 Details, 5 Summary, 0 Exit.

## Project structure
| File | Purpose |
|---|---|
| `streaks.py` | Pure date and streak logic (no I/O) |
| `habit_tracker.py` | JSON storage + interactive CLI |
| `test_streaks.py` | Unit tests |
| `habits.json` | Sample dataset with multiple days and active streaks |

## Streak calculation logic
Every date is mapped to an integer **period index**, so "consecutive" always means "index differs by exactly 1":

- **daily:** `index = date.toordinal()` (each calendar day is +1)
- **weekdays:** `index = (monday.toordinal() // 7) * 5 + weekday` (Mon–Fri only; Friday → next Monday is +1, so weekends never break a streak and weekend check-ins are ignored)
- **weekly:** `index = monday.toordinal() // 7` (one check-in anywhere in a Mon–Sun week counts)

Because indices come from `toordinal()`, month and year transitions (e.g. 30 Nov → 1 Dec, 31 Dec → 1 Jan, leap days) need no special handling.

**Longest streak:** sort the unique indices and find the longest run where `index[i] == index[i-1] + 1`.

**Current streak:** start at the current period and walk backwards while the index is in the check-in set. If the current period is not yet logged but still open (e.g. today for a daily habit), the walk starts from the previous period, so the streak only breaks once a full period has been missed.

**Monthly completion rate:**
`rate = completed periods / expected periods × 100`, where expected periods are counted from `max(first of month, habit creation date)` to `min(end of month, today)`.

## Validation & error handling
- Empty names, unknown frequencies and duplicate habit names are rejected
- Same-date duplicate check-ins: `Error: 'X' is already checked in for YYYY-MM-DD.`
- Future dates and malformed dates are rejected
- A corrupted data file exits with a clear message

## Screenshots
Add terminal screenshots here (summary view, details view, duplicate rejection).

## Author
Madaka Nandini — CodeNova Python Programming Internship, Batch 02
