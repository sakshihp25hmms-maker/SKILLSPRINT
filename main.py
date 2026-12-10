"""SkillSprint: menu-driven course engagement analytics."""
import database
from analysis import EngagementAnalyzer

MENU = """
===== SkillSprint =====
1. Data cleaning report
2. Overall engagement
3. Course-wise summary
4. Search a student
5. At-risk students by course
6. Save charts
0. Exit"""


def main():
    app = EngagementAnalyzer()
    database.save(app.df)
    while True:
        print(MENU)
        choice = input("Enter choice: ").strip()
        if choice == "1":
            print(f"Rows before: {len(app.raw)}  after: {len(app.df)}")
            print("Blank values filled:", int(app.raw.drop_duplicates()[["quiz_score", "rating"]].isna().sum().sum()))
        elif choice == "2":
            for key, value in app.overall().items():
                print(f"{key}: {value}")
        elif choice == "3":
            print(app.course_summary().to_string())
        elif choice == "4":
            rows = database.find_student(input("Student ID (e.g. S0001): ").strip().upper())
            if not rows:
                print("Student not found.")
            for course, pct, quiz, status in rows:
                print(f"{course} | {pct}% complete | quiz {quiz:.0f} | {status}")
        elif choice == "5":
            for course, count in database.at_risk_counts():
                print(f"{course}: {count}")
        elif choice == "6":
            print("Charts saved in", app.save_charts())
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Invalid choice, try again.")


if __name__ == "__main__":
    main()
