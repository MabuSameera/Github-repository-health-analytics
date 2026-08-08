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

pr_data = []

print(f"Collecting pull request data for {len(repos)} repositories...\n")


def get_pull_requests(repo_name, max_retries=3):

    url = f"https://api.github.com/repos/{repo_name}/pulls"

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

    pull_requests = get_pull_requests(repo_name)

    if pull_requests is not None:

        open_prs = 0
        closed_prs = 0
        merged_prs = 0

        closing_times = []

        for pr in pull_requests:

            created = pd.to_datetime(
                pr["created_at"]
            )

            if pr["state"] == "open":

                open_prs += 1

            else:

                closed_prs += 1

                if pr["closed_at"]:

                    closed = pd.to_datetime(
                        pr["closed_at"]
                    )

                    closing_time = (
                        closed - created
                    ).total_seconds() / 86400

                    closing_times.append(
                        closing_time
                    )

                if pr["merged_at"]:

                    merged_prs += 1

        avg_pr_closing_days = (
            sum(closing_times) /
            len(closing_times)
            if closing_times else 0
        )

        pr_data.append({

            "full_name": repo_name,

            "prs_returned":
                len(pull_requests),

            "open_prs":
                open_prs,

            "closed_prs":
                closed_prs,

            "merged_prs":
                merged_prs,

            "avg_pr_closing_days":
                avg_pr_closing_days

        })

        print(
            f"{index + 1}/100 - "
            f"{repo_name} - "
            f"{len(pull_requests)} PRs"
        )

    else:

        print(
            f"{index + 1}/100 - "
            f"{repo_name} - FAILED"
        )

    time.sleep(0.5)


pr_df = pd.DataFrame(pr_data)

os.makedirs("data/raw", exist_ok=True)

output_path = "data/raw/pull_requests.csv"

pr_df.to_csv(
    output_path,
    index=False
)

print("\n--------------------------------")
print("Pull request data collection complete!")
print("--------------------------------")

print(
    f"Repositories successfully collected: "
    f"{len(pr_df)}"
)

print(f"Saved to: {output_path}")