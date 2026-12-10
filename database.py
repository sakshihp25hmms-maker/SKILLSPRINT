"""SQLite storage and queries."""
import sqlite3
from contextlib import closing
from pathlib import Path

DB = Path(__file__).parent / "database" / "skillsprint.db"


def save(df):
    DB.parent.mkdir(exist_ok=True)
    with closing(sqlite3.connect(DB)) as con:
        df.to_sql("enrolments", con, if_exists="replace", index=False)
    return len(df)


def query(sql, params=()):
    with closing(sqlite3.connect(DB)) as con:
        return con.execute(sql, params).fetchall()


def find_student(student_id):
    return query("SELECT course, completion_pct, quiz_score, status "
                 "FROM enrolments WHERE student_id = ?", (student_id,))


def at_risk_counts():
    return query("SELECT course, COUNT(*) FROM enrolments WHERE status = 'At risk' "
                 "GROUP BY course ORDER BY COUNT(*) DESC")
