"""
Top-Recruiter Views — Admin Console (Streamlit)
--------------------------------------------------
Run with:  streamlit run app_task18.py
"""

import streamlit as st

from top_recruiters import load_data, recruiter_summary, top_recruiters

st.set_page_config(page_title="PlaceMux — Admin: Top Recruiters", layout="wide")

st.title("PlaceMux — Admin Console: Top Recruiters")
st.caption("Admin Console & Review Queue · Task 18")

data = load_data("recruiters_dataset.csv")
summary = recruiter_summary(data)

# ---- Platform-wide snapshot ----
st.subheader("Platform snapshot")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Active recruiters", len(summary))
c2.metric("Total jobs posted", int(summary["jobs_posted"].sum()))
c3.metric("Total hires", int(summary["hires"].sum()))
c4.metric("Platform fill rate", f"{round(summary['hires'].sum() / summary['jobs_posted'].sum() * 100, 1)}%")

st.divider()

# ---- Ranking selector ----
st.subheader("Top recruiters")
metric_choice = st.selectbox(
    "Rank by",
    ["hires", "fill_rate_%", "avg_time_to_hire_days"],
    format_func=lambda x: {
        "hires": "Most hires (productivity)",
        "fill_rate_%": "Highest fill rate (effectiveness)",
        "avg_time_to_hire_days": "Fastest time-to-hire (speed)"
    }[x]
)

ranked = top_recruiters(summary, by=metric_choice, n=10)
st.dataframe(ranked.rename(columns={
    "recruiter_name": "Recruiter", "company_name": "Company", "jobs_posted": "Jobs Posted",
    "hires": "Hires", "fill_rate_%": "Fill Rate (%)", "avg_applications_per_job": "Avg Apps/Job",
    "avg_time_to_hire_days": "Avg Time to Hire (days)"
}).drop(columns=["recruiter_id"]).reset_index(drop=True))

if metric_choice == "avg_time_to_hire_days":
    chart_data = ranked.set_index("recruiter_name")["avg_time_to_hire_days"]
else:
    chart_data = ranked.set_index("recruiter_name")[metric_choice]
st.bar_chart(chart_data)

st.divider()

# ---- Recruiters with zero hires — worth an admin's attention ----
st.subheader("⚠️ Recruiters with zero hires")
st.caption("Posting jobs but not converting — worth a check-in, could be new to the platform or "
           "posting roles that aren't attracting the right candidates.")
zero_hire = summary[summary["hires"] == 0]
if zero_hire.empty:
    st.success("Every active recruiter has at least one hire.")
else:
    st.warning(f"{len(zero_hire)} recruiter(s) with zero hires so far.")
    st.dataframe(zero_hire.drop(columns=["recruiter_id"]).reset_index(drop=True))

st.divider()
st.caption("Mode: TEST DATA — sample recruiter/job data, not a live admin console feed. "
           "Swap load_data() for real recruiter/job records before treating this as production truth.")
