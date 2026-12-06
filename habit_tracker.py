"""Personal Habit & Daily Streak Tracker - interactive CLI.
Run: python habit_tracker.py [--file habits.json]"""
import argparse
import json
import sys
from datetime import date, datetime
from pathlib import Path

import streaks

DEFAULT_FILE = Path(__file__).with_name("habits.json")


class HabitError(ValueError):
    """Validation problem shown to the user."""


class HabitStore:
    def __init__(self, path):
        self.path = Path(path)
        self.habits = {}
        self.load()

    def load(self):
        if not self.path.exists():
            return
        try:
            self.habits = json.loads(self.path.read_text(encoding="utf-8"))["habits"]
        except (json.JSONDecodeError, KeyError) as e:
            raise SystemExit(f"Data file {self.path} is corrupted: {e}")

    def save(self):
        self.path.write_text(json.dumps({"habits": self.habits}, indent=2), encoding="utf-8")

    def _find(self, name):
        for h in self.habits.values():
            if h["name"].lower() == name.strip().lower():
                return h
        raise HabitError(f"No habit named '{name}'.")

    def create(self, name, freq, created=None):
        name = name.strip()
        if not name:
            raise HabitError("Habit name cannot be empty.")
        if freq not in streaks.FREQUENCIES:
            raise HabitError(f"Frequency must be one of {streaks.FREQUENCIES}.")
        if any(h["name"].lower() == name.lower() for h in self.habits.values()):
            raise HabitError(f"Habit '{name}' already exists.")
        hid = str(max([int(k) for k in self.habits] + [0]) + 1)
        self.habits[hid] = {"name": name, "frequency": freq,
                            "created": (created or date.today()).isoformat(), "checkins": []}
        self.save()

    def delete(self, name):
        h = self._find(name)
        key = next(k for k, v in self.habits.items() if v is h)
        del self.habits[key]
        self.save()

    def check_in(self, name, day=None):
        h = self._find(name)
        day = day or date.today()
        if day > date.today():
            raise HabitError("Cannot log a check-in for a future date.")
        if day < date.fromisoformat(h["created"]):
            h["created"] = day.isoformat()  # back-fill earlier than creation
        if day.isoformat() in {c["date"] for c in h["checkins"]}:
            raise HabitError(f"'{h['name']}' is already checked in for {day}.")
        h["checkins"].append({"date": day.isoformat(),
                              "timestamp": datetime.now().isoformat(timespec="seconds")})
        self.save()

    @staticmethod
    def dates(h):
        return [date.fromisoformat(c["date"]) for c in h["checkins"]]

    def stats(self, h, today=None):
        today = today or date.today()
        d, f = self.dates(h), h["frequency"]
        done, exp, pct = streaks.monthly_rate(f, d, today.year, today.month,
                                              date.fromisoformat(h["created"]), today)
        return {"current": streaks.current_streak(f, d, today),
                "longest": streaks.longest_streak(f, d),
                "done": done, "expected": exp, "rate": pct}


def parse_date(text):
    try:
        return date.fromisoformat(text.strip()) if text.strip() else date.today()
    except ValueError:
        raise HabitError("Use date format YYYY-MM-DD.")


def show_all(store):
    if not store.habits:
        print("No habits yet. Create one first.")
        return
    print(f"\n{'Habit':<24}{'Freq':<10}{'Streak':<8}{'Best':<6}This month")
    print("-" * 64)
    for h in store.habits.values():
        s = store.stats(h)
        print(f"{h['name']:<24}{h['frequency']:<10}{s['current']:<8}{s['longest']:<6}"
              f"{s['done']}/{s['expected']} ({s['rate']}%)")


def show_detail(store, name):
    h = store._find(name)
    s = store.stats(h)
    print(f"\n{h['name']} [{h['frequency']}] since {h['created']}")
    print(f"Current streak : {s['current']}\nLongest streak : {s['longest']}")
    print(f"Month rate     : {s['done']}/{s['expected']} = {s['rate']}%")
    print("Last check-ins :", ", ".join(sorted(c["date"] for c in h["checkins"])[-7:]) or "none")


MENU = """
=== Habit Tracker ===
1) Create habit      4) Habit details
2) Delete habit      5) Summary of all habits
3) Check in          0) Exit"""


def main():
    ap = argparse.ArgumentParser(description="Habit & streak tracker")
    ap.add_argument("--file", default=str(DEFAULT_FILE), help="JSON data file")
    store = HabitStore(ap.parse_args().file)
    while True:
        print(MENU)
        choice = input("Choose: ").strip()
        try:
            if choice == "1":
                store.create(input("Name: "), input("Frequency (daily/weekdays/weekly): ").strip().lower())
                print("Habit created.")
            elif choice == "2":
                store.delete(input("Name to delete: "))
                print("Habit deleted.")
            elif choice == "3":
                store.check_in(input("Habit name: "), parse_date(input("Date YYYY-MM-DD (blank = today): ")))
                print("Check-in logged.")
            elif choice == "4":
                show_detail(store, input("Habit name: "))
            elif choice == "5":
                show_all(store)
            elif choice == "0":
                print("Bye!")
                return
            else:
                print("Invalid choice.")
        except HabitError as e:
            print(f"Error: {e}")
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            return


if __name__ == "__main__":
    main()
