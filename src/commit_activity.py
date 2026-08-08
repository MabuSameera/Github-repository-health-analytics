import requests
import pandas as pd
import os
import time
from dotenv import load_dotenv

load_dotenv()

token = os.getenv("GITHUB_TOKEN")

headers = {
    "Authorization": f"Bearer {token}",
    "Accept": "application/vnd.github+json"
}

repos = pd.read_csv("data/raw/repositories.csv")

commit_data = []

print(f"Collecting commit activity for {len(repos)} repositories...\n")


def get_commits(repo_name, max_retries=3):

    url = f"https://api.github.com/repos/{repo_name}/commits"

    params = {
        "per_page": 100
    }

    for attempt in range(max_retries):

        try:

            response = requests.get(
                url,
                headers=headers,
                params=params,
                timeout=30
            )

            if response.status_code == 200:
                return response.json()

            elif response.status_code == 403:
                print(f"Rate limit reached: {repo_name}")
                return None

            elif response.status_code == 404:
                print(f"Repository not found: {repo_name}")
                return None

            else:
                print(
                    f"Status {response.status_code}: "
                    f"{repo_name}"
                )

        except requests.exceptions.RequestException:

            print(
                f"Connection error: {repo_name} "
                f"(attempt {attempt + 1}/{max_retries})"
            )

            if attempt < max_retries - 1:
                time.sleep(3)

    return None

for index, row in repos.iterrows():

    repo_name = row["full_name"]

    commits = get_commits(repo_name)

    if commits:

        commit_count = len(commits)

        dates = []

        for commit in commits:

            date = commit["commit"]["author"]["date"]

            dates.append(pd.to_datetime(date))

        dates = sorted(dates)

        first_commit_date = dates[0]
        latest_commit_date = dates[-1]

        commits_last_100 = commit_count

        if len(dates) > 1:

            activity_period_days = (
                latest_commit_date - first_commit_date
            ).days

        else:

            activity_period_days = 0

        if activity_period_days > 0:

            commits_per_day = (
                commit_count / activity_period_days
            )

        else:

            commits_per_day = 0

        commit_data.append({

            "full_name": repo_name,

            "commits_last_100":
                commits_last_100,

            "first_commit_date":
                first_commit_date,

            "latest_commit_date":
                latest_commit_date,

            "activity_period_days":
                activity_period_days,

            "commits_per_day":
                commits_per_day

        })

        print(
            f"{index + 1}/100 - "
            f"{repo_name} - "
            f"{commit_count} commits"
        )

    else:

        print(
            f"{index + 1}/100 - "
            f"{repo_name} - FAILED"
        )

    time.sleep(0.5)

commit_df = pd.DataFrame(commit_data)
os.makedirs("data/raw", exist_ok=True)
output_path = "data/raw/commit_activity.csv"

commit_df.to_csv(
    output_path,
    index=False
)

print("\n--------------------------------")
print("Commit activity collection complete!")
print("--------------------------------")

print(
    f"Repositories successfully collected: "
    f"{len(commit_df)}"
)

print(f"Saved to: {output_path}")