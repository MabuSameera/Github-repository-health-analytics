import requests
import os
from dotenv import load_dotenv
load_dotenv()
token = os.getenv("GITHUB_TOKEN")
print("Token loaded:", token is not None)
headers = {
    "Authorization": f"Bearer {token}",
    "Accept": "application/vnd.github+json"
}
url = "https://api.github.com/repos/pandas-dev/pandas"
response = requests.get(url, headers=headers)
print("Status Code:", response.status_code)
data = response.json()
print("Repository:", data["full_name"])
print("Stars:", data["stargazers_count"])
print("Forks:", data["forks_count"])
print("Open Issues:", data["open_issues_count"])