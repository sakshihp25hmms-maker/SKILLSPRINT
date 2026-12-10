"""Creates a sample (made-up) dataset with a few deliberate errors."""
from pathlib import Path
import numpy as np
import pandas as pd

BASE = Path(__file__).parent
COURSES = {  # course: (category, total lessons, chance a lesson gets done)
    "Python Basics": ("Programming", 30, 0.70),
    "Excel for Business": ("Productivity", 24, 0.80),
    "Digital Marketing": ("Marketing", 20, 0.60),
    "Supply Chain Fundamentals": ("Operations", 28, 0.65),
    "Data Visualisation": ("Analytics", 18, 0.50),
}

rng = np.random.default_rng(42)
rows = []
for i in range(1, 501):
    course = str(rng.choice(list(COURSES)))
    category, total, p = COURSES[course]
    done = int(rng.binomial(total, np.clip(p + rng.normal(0, 0.25), 0.02, 1)))
    rows.append({
        "student_id": f"S{i:04d}", "course": course, "category": category,
        "enrol_date": str(pd.Timestamp("2026-01-01") + pd.Timedelta(days=int(rng.integers(0, 270))))[:10],
        "lessons_done": done, "total_lessons": total,
        "hours_watched": round(float(done * rng.uniform(0.2, 0.5)), 1),
        "quiz_score": round(float(np.clip(40 + 50 * done / total + rng.normal(0, 8), 0, 100))),
        "rating": int(rng.integers(3, 6)),
    })
df = pd.DataFrame(rows)
df.loc[df.sample(25, random_state=1).index, "quiz_score"] = np.nan
df.loc[df.sample(20, random_state=2).index, "rating"] = np.nan
messy = df.sample(30, random_state=3).index
df.loc[messy, "course"] = "  " + df.loc[messy, "course"].str.lower()
df = pd.concat([df, df.sample(15, random_state=4)])
df.to_csv(BASE / "data" / "course_engagement.csv", index=False)
print("Sample data created:", len(df), "rows")
