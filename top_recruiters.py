"""
Top-Recruiter Views — Task 18
--------------------------------------------
For the admin console: ranks individual recruiters (not just companies)
by activity and effectiveness, so an admin reviewing the platform can
see who's actually driving hires vs. who's posting jobs that go nowhere.

Swap load_data() for a real DB query when ready.
"""

import pandas as pd


def load_data(path: str = "recruiters_dataset.csv") -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["posted_date", "hired_date"])
    return df


def recruiter_summary(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for recruiter_id, grp in df.groupby("recruiter_id"):
        name = grp["recruiter_name"].iloc[0]
        company = grp["company_name"].iloc[0]
        jobs_posted = len(grp)
        filled = grp[grp["status"] == "Filled"]
        hires = len(filled)
        fill_rate = round(hires / jobs_posted * 100, 1) if jobs_posted else 0
        total_applications = grp["applications_received"].sum()
        avg_apps_per_job = round(total_applications / jobs_posted, 1) if jobs_posted else 0

        time_to_hire = (filled["hired_date"] - filled["posted_date"]).dt.days
        avg_tth = round(time_to_hire.mean(), 1) if not time_to_hire.empty else None

        rows.append({
            "recruiter_id": recruiter_id,
            "recruiter_name": name,
            "company_name": company,
            "jobs_posted": jobs_posted,
            "hires": hires,
            "fill_rate_%": fill_rate,
            "avg_applications_per_job": avg_apps_per_job,
            "avg_time_to_hire_days": avg_tth,
        })

    return pd.DataFrame(rows)


def top_recruiters(summary: pd.DataFrame, by: str = "hires", n: int = 5) -> pd.DataFrame:
    """Rank by a chosen metric. 'hires' = most productive. 'fill_rate_%' =
    most effective relative to volume. 'avg_time_to_hire_days' (ascending)
    = fastest closers."""
    ascending = by == "avg_time_to_hire_days"
    return summary.sort_values(by, ascending=ascending, na_position="last").head(n)


if __name__ == "__main__":
    data = load_data("recruiters_dataset.csv")
    summary = recruiter_summary(data)

    print("=== Recruiter Summary ===")
    print(summary.to_string(index=False))

    print("\n=== Top recruiters by hires ===")
    print(top_recruiters(summary, by="hires").to_string(index=False))

    print("\n=== Top recruiters by fill rate ===")
    print(top_recruiters(summary, by="fill_rate_%").to_string(index=False))

    print("\n=== Fastest recruiters (avg time to hire) ===")
    print(top_recruiters(summary, by="avg_time_to_hire_days").to_string(index=False))

    summary.to_csv("recruiter_summary_output.csv", index=False)
