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

contributors_data = []

print(f"Collecting contributor data for {len(repos)} repositories...\n")


def get_contributors(repo_name, max_retries=3):

    url = f"https://api.github.com/repos/{repo_name}/contributors?per_page=100"
    for attempt in range(max_retries):

        try:

            response = requests.get(
                url,
                headers=headers,
                timeout=30
            )

            if response.status_code == 200:
                return response.json()

            elif response.status_code == 403:
                print(f"Rate limit reached for {repo_name}")
                return None

            elif response.status_code == 404:
                print(f"Repository not found: {repo_name}")
                return None

            else:
                print(
                    f"Status {response.status_code} "
                    f"for {repo_name}"
                )

        except requests.exceptions.RequestException as error:

            print(
                f"Connection error for {repo_name} "
                f"(attempt {attempt + 1}/{max_retries})"
            )

            if attempt < max_retries - 1:
                time.sleep(3)

    return None
for index, row in repos.iterrows():

    repo_name = row["full_name"]

    contributors = get_contributors(repo_name)

    if contributors is not None:

        contributor_count = len(contributors)

        total_contributions = sum(
            contributor.get("contributions", 0)
            for contributor in contributors
        )

        if total_contributions > 0:

            top_contributor = max(
                contributor.get("contributions", 0)
                for contributor in contributors
            )

            top_contributor_share = (
                top_contributor / total_contributions
            )

        else:

            top_contributor_share = 0

        contributors_data.append({
            "full_name": repo_name,
            "contributor_count": contributor_count,
            "total_contributions": total_contributions,
            "top_contributor_share": top_contributor_share
        })

        print(
            f"{index + 1}/100 - "
            f"{repo_name} - "
            f"{contributor_count} contributors"
        )

    else:

        print(
            f"{index + 1}/100 - "
            f"{repo_name} - FAILED"
        )

    time.sleep(0.5)
contributors_df = pd.DataFrame(contributors_data)
os.makedirs("data/raw", exist_ok=True)
output_path = "data/raw/contributors.csv"

contributors_df.to_csv(
    output_path,
    index=False
)

print("\n--------------------------------")
print("Contributor data collection complete!")
print("--------------------------------")

print(
    f"Repositories successfully collected: "
    f"{len(contributors_df)}"
)

print(f"Saved to: {output_path}")