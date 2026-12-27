import json
from datetime import datetime, timedelta
from pathlib import Path


class InvalidEntryError(Exception):
    """Custom exception for invalid expense or study entries."""
    pass


class ActivityTracker:
    def __init__(self, filepath: str = "tracker_data.json"):
        self.filepath = Path(filepath)
        self.data = self._load_data()

    def _load_data(self) -> dict:
        if not self.filepath.exists():
            return {"expenses": [], "study_logs": []}
        try:
            with self.filepath.open("r", encoding="utf-8") as file:
                return json.load(file)
        except (json.JSONDecodeError, OSError):
            print("Warning: Data file corrupted or unreadable. Starting fresh.")
            return {"expenses": [], "study_logs": []}

    def _save_data(self) -> None:
        with self.filepath.open("w", encoding="utf-8") as file:
            json.dump(self.data, file, indent=4)

    def add_expense(self, amount: float, category: str, note: str = "") -> None:
        if amount <= 0:
            raise InvalidEntryError("Expense amount must be greater than zero.")
        if not category.strip():
            raise InvalidEntryError("Category cannot be empty.")

        entry = {
            "date": datetime.now().strftime("%Y-%m-%d"),
            "amount": round(amount, 2),
            "category": category.strip().title(),
            "note": note.strip(),
        }
        self.data["expenses"].append(entry)
        self._save_data()

    def add_study_session(self, hours: float, subject: str) -> None:
        if not (0 < hours <= 24):
            raise InvalidEntryError("Study hours must be between 0 and 24.")
        if not subject.strip():
            raise InvalidEntryError("Subject cannot be empty.")

        entry = {
            "date": datetime.now().strftime("%Y-%m-%d"),
            "hours": round(hours, 2),
            "subject": subject.strip().title(),
        }
        self.data["study_logs"].append(entry)
        self._save_data()

    def get_weekly_summary(self) -> tuple[dict[str, float], dict[str, float]]:
        cutoff = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")

        recent_expenses = [e for e in self.data["expenses"] if e["date"] >= cutoff]
        recent_studies = [s for s in self.data["study_logs"] if s["date"] >= cutoff]

        expense_categories = {e["category"] for e in recent_expenses}
        study_subjects = {s["subject"] for s in recent_studies}

        expense_breakdown = {
            cat: round(sum(e["amount"] for e in recent_expenses if e["category"] == cat), 2)
            for cat in sorted(expense_categories)
        }
        study_breakdown = {
            sub: round(sum(s["hours"] for s in recent_studies if s["subject"] == sub), 2)
            for sub in sorted(study_subjects)
        }
        return expense_breakdown, study_breakdown


def main() -> None:
    tracker = ActivityTracker()

    while True:
        print("\n--- Personal Expense & Study Tracker ---")
        print("1. Log an Expense")
        print("2. Log a Study Session")
        print("3. View 7-Day Summary")
        print("4. Exit")

        choice = input("Choose an option (1-4): ").strip()

        try:
            if choice == "1":
                amount = float(input("Amount (INR): "))
                category = input("Category (Food, Books, Travel, Other): ")
                note = input("Short note (optional): ")
                tracker.add_expense(amount, category, note)
                print("Expense saved.")

            elif choice == "2":
                hours = float(input("Hours studied: "))
                subject = input("Subject (Python, C++, Math, etc.): ")
                tracker.add_study_session(hours, subject)
                print("Study session saved.")

            elif choice == "3":
                expenses, studies = tracker.get_weekly_summary()
                print("\n[Last 7 Days - Expenses]")
                if expenses:
                    for cat, total in expenses.items():
                        print(f"  {cat}: ₹{total:.2f}")
                else:
                    print("  No expenses logged this week.")

                print("\n[Last 7 Days - Study Hours]")
                if studies:
                    for sub, hrs in studies.items():
                        print(f"  {sub}: {hrs:.2f} hrs")
                else:
                    print("  No study sessions logged this week.")

            elif choice == "4":
                print("Goodbye!")
                break
            else:
                print("Please enter a valid option (1-4).")

        except ValueError:
            print("Input error: Please enter a valid number.")
        except InvalidEntryError as err:
            print(f"Validation error: {err}")


if __name__ == "__main__":
    main()
