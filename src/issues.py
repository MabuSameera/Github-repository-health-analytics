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

issue_data = []

print(f"Collecting issue data for {len(repos)} repositories...\n")


def get_issues(repo_name, max_retries=3):

    url = f"https://api.github.com/repos/{repo_name}/issues"

    params = {
        "state": "all",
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

    issues = get_issues(repo_name)

    if issues is not None:

        actual_issues = [
            issue for issue in issues
            if "pull_request" not in issue
        ]

        open_issues = sum(
            1 for issue in actual_issues
            if issue["state"] == "open"
        )

        closed_issues = sum(
            1 for issue in actual_issues
            if issue["state"] == "closed"
        )

        response_times = []
        closing_times = []

        for issue in actual_issues:

            created = pd.to_datetime(
                issue["created_at"]
            )

            updated = pd.to_datetime(
                issue["updated_at"]
            )

            if issue["state"] == "closed" and issue["closed_at"]:

                closed = pd.to_datetime(
                    issue["closed_at"]
                )

                closing_time = (
                    closed - created
                ).total_seconds() / 86400

                closing_times.append(
                    closing_time
                )

            else:

                response_time = (
                    updated - created
                ).total_seconds() / 86400

                response_times.append(
                    response_time
                )

        avg_closing_days = (
            sum(closing_times) /
            len(closing_times)
            if closing_times else 0
        )

        avg_response_days = (
            sum(response_times) /
            len(response_times)
            if response_times else 0
        )

        issue_data.append({

            "full_name": repo_name,

            "issues_returned":
                len(actual_issues),

            "open_issues":
                open_issues,

            "closed_issues":
                closed_issues,

            "avg_issue_closing_days":
                avg_closing_days,

            "avg_issue_response_days":
                avg_response_days

        })

        print(
            f"{index + 1}/100 - "
            f"{repo_name} - "
            f"{len(actual_issues)} issues"
        )

    else:

        print(
            f"{index + 1}/100 - "
            f"{repo_name} - FAILED"
        )

    time.sleep(0.5)


issue_df = pd.DataFrame(issue_data)

os.makedirs("data/raw", exist_ok=True)

output_path = "data/raw/issues.csv"

issue_df.to_csv(
    output_path,
    index=False
)

print("\n--------------------------------")
print("Issue data collection complete!")
print("--------------------------------")

print(
    f"Repositories successfully collected: "
    f"{len(issue_df)}"
)

print(f"Saved to: {output_path}")