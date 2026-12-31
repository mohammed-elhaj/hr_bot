"""Create demo vacation balances for the mock users in backend/app.py.

Run from the repository's HR_Chatbot-main folder:
    python scripts/seed_demo_data.py
It writes backend/data/vacations.csv (ignored by git) and never overwrites
an existing file unless you pass --force.
"""
import csv
import sys
from datetime import date
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "backend" / "data"
FIELDS = ["employee_id", "name", "position", "department",
          "annual_balance", "used_days", "remaining_balance", "last_updated"]
EMPLOYEES = [
    (1001, "محمد احمد", "Engineer", "IT", 30, 5, 25),
    (1002, "سارة احمد", "Accountant", "Finance", 30, 12, 18),
    (9001, "Admin User", "HR Manager", "HR", 30, 0, 30),
]


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    target = DATA_DIR / "vacations.csv"
    if target.exists() and "--force" not in sys.argv:
        print(f"{target} already exists; pass --force to overwrite")
        return
    today = date.today().isoformat()
    with target.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(FIELDS)
        for row in EMPLOYEES:
            writer.writerow([*row, today])
    print(f"Wrote {len(EMPLOYEES)} demo employees to {target}")


if __name__ == "__main__":
    main()
