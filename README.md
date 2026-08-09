# 📊 GitHub Repository Health Analytics

Assessing and classifying open-source project sustainability using GitHub activity and maintenance signals.

## Overview
Companies increasingly depend on open-source libraries, but most have no systematic way to assess whether a project is actively maintained or quietly dying before adopting it as a dependency. This project analyzes **100 popular GitHub repositories** using the GitHub REST API to build a composite health score and classify each repo as **Healthy**, **At Risk**, or **Abandoned** — based on trends in commit activity, contributor concentration, and issue/PR responsiveness, rather than a single vanity metric like star count.

## Business Problem
*"Is this open-source dependency safe to build on, or is it at risk of being abandoned?"*

Star count and forks are lagging, misleading signals — a repo can have 500K stars and still be effectively unmaintained. This project builds a more reliable, multi-factor health score that engineering and procurement teams could use to flag dependency risk early.

## Data Collection
Data was collected directly from the **GitHub REST API** across 100 repositories, pulling four separate data sources per repo:

| Script | Data Collected |
|---|---|
| `github_api.py` | API authentication and connection test |
| `commit_activity.py` | Commit history, commit frequency, activity period |
| `contributors.py` | Contributor count, total contributions, top-contributor share |
| `issues.py` | Issue counts, average response and closing time |
| `pull_requests.py` | PR counts, merge rate, average closing time |

Each script hits the relevant GitHub endpoint (`/commits`, `/contributors`, `/issues`, `/pulls`), handles rate limiting (403), missing repos (404), and connection retries, then saves results to CSV under `data/raw/`.

## Metric Engineering & Health Scoring
Raw data from all sources was merged and used to engineer the following features per repository:

- **Commit activity score** — commits per day, normalized
- **Recency score** — days since last commit (lower = healthier)
- **Community score** — contributor count and total contributions
- **Maintenance score** — issue closure rate and average response/closing time
- **Bus factor score** — how concentrated commits are among the top contributor (`top_contributor_share`) — a high concentration means the project depends heavily on one person

These were combined into a single weighted **`health_score` (0–100)**, which maps to a `health_status` of Healthy / At Risk / Abandoned.

## Key Findings
Based on the analysis of 100 repositories:

- **41% of repos were classified As Risk, 37% Abandoned, and only 22% Healthy** — even among widely-used, high-star projects, the majority show signs of maintenance risk.
- **Bus factor is the strongest predictor of poor health.** `top_contributor_share` had the strongest correlation with health score (r ≈ -0.66) — repos where one contributor accounts for the majority of commits score dramatically lower, and average **109 days since last commit** vs. just **2 days** for well-distributed repos.
- **Star count is a poor health signal.** Stars showed almost no correlation with health score (r ≈ -0.13), confirming that popularity does not indicate active maintenance.
- **Commit frequency and contributor count are meaningfully predictive** (r ≈ 0.45 and 0.31 respectively) — active, distributed contribution is a better leading indicator than any single snapshot metric.
- **Average health score across all repos was 49.4/100**, with an average of ~28 contributors and ~187K stars per repo — showing that even "flagship" open-source projects often carry real sustainability risk.

## Dashboard
An interactive Streamlit dashboard (`app.py`) lets users filter by health status, search a specific repository, and explore:
- Portfolio-level health distribution and executive insights
- Top 10 healthiest repos and top 10 repos requiring attention
- Stars vs. health score and contributors vs. health score scatter plots
- Commit activity and language breakdowns
- A full sortable repository explorer table

🔗 **[(https://app-repository-health-analytics-wfyjn3sogyt9aspzk7yeps.streamlit.app/)]** — *(deploy via [Streamlit Community Cloud](https://share.streamlit.io) for a free public URL)*

**Run it locally:**
```bash
git clone <your-repo-url>
cd <your-repo-folder>
pip install -r requirements.txt
streamlit run app.py
```

## Tools Used
`Python` (pandas, requests) · GitHub REST API · Streamlit · Jupyter Notebook

## Repository Structure
```
Github repository health analytics/
│
├── data/
│   ├── raw/
│   │   ├── contributors.csv
│   │   ├── commit_activity.csv
│   │   ├── issues.csv
│   │   └── pull_requests.csv
│   │
│   └── processed/
│       └── repository_health_dashboard.csv
│
├── Notebooks/
│   ├── 01_data_collection.ipynb
│   └── 02_data_cleaning_eda.ipynb
│
├── src/
│   ├── github_api.py
│   ├── contributors.py
│   ├── commit_activity.py
│   ├── issues.py
│   └── pull_requests.py
│
├── dashboard/
│   └── app.py
│
├── .gitignore
├── README.md
└── requirements.txt
```

## Recommendation
This scoring framework could be extended into an internal engineering tool that flags at-risk dependencies before they become production or security liabilities — surfacing bus-factor risk in particular, since it was the single strongest predictor of project abandonment in this analysis.
