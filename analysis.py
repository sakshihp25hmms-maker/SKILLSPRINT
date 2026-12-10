"""Loading, cleaning, analysis and charts."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE = Path(__file__).parent
DATA = BASE / "data" / "course_engagement.csv"
CHARTS = BASE / "outputs" / "charts"


class EngagementAnalyzer:
    def __init__(self, path=DATA):
        self.raw = pd.read_csv(path)
        self.df = self.clean(self.raw)

    def clean(self, raw):
        df = raw.copy()
        names = {n.lower(): n for n in df["course"] if n == n.strip() and not n.islower()}
        df["course"] = df["course"].str.strip().str.lower().map(names)
        df = df.drop_duplicates(subset=["student_id", "course"])
        # Fill blanks with the median of the same course
        for col in ["quiz_score", "rating"]:
            df[col] = df[col].fillna(df.groupby("course")[col].transform("median"))
        df["completion_pct"] = (df["lessons_done"] / df["total_lessons"] * 100).round(1)
        df["status"] = np.select(
            [df["completion_pct"] >= 80, df["completion_pct"] >= 40],
            ["Completed", "In progress"], default="At risk")
        return df

    def course_summary(self):
        out = self.df.groupby("course").agg(
            students=("student_id", "count"),
            avg_completion=("completion_pct", "mean"),
            avg_hours=("hours_watched", "mean"),
            avg_quiz=("quiz_score", "mean"),
            avg_rating=("rating", "mean"))
        out["at_risk_pct"] = self.df.groupby("course")["status"].apply(
            lambda s: (s == "At risk").mean() * 100)
        return out.round(1).sort_values("avg_completion", ascending=False)

    def overall(self):
        c = self.df["completion_pct"]
        return {"Students": len(self.df),
                "Average completion %": round(float(np.mean(c)), 1),
                "Median completion %": round(float(np.median(c)), 1),
                "At-risk students": int((self.df["status"] == "At risk").sum()),
                "Completion vs quiz correlation":
                    round(float(np.corrcoef(c, self.df["quiz_score"])[0, 1]), 2)}

    def save_charts(self):
        CHARTS.mkdir(parents=True, exist_ok=True)
        s = self.course_summary()
        monthly = self.df.groupby(self.df["enrol_date"].str[:7]).size()
        charts = [
            ("completion_by_course", s["avg_completion"], "barh", "Average completion % by course"),
            ("at_risk_by_course", s["at_risk_pct"], "barh", "At-risk students % by course"),
            ("status_split", self.df["status"].value_counts(), "pie", "Learner status"),
            ("monthly_enrolments", monthly, "line", "Enrolments by month"),
        ]
        for name, data, kind, title in charts:
            plt.figure(figsize=(8, 5))
            extra = {"autopct": "%1.0f%%", "ylabel": ""} if kind == "pie" else {}
            data.plot(kind=kind, title=title, **extra)
            plt.tight_layout()
            plt.savefig(CHARTS / f"{name}.png")
            plt.close()
        return CHARTS
