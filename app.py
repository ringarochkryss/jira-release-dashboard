from flask import Flask, render_template
import requests
from requests.auth import HTTPBasicAuth
import os
import time

app = Flask(__name__)

JIRA_URL = os.environ.get("JIRA_URL")
EMAIL = os.environ.get("JIRA_EMAIL")
API_TOKEN = os.environ.get("JIRA_API_TOKEN")

# Simple cache
cache = {
    "data": None,
    "timestamp": 0
}

CACHE_SECONDS = 300  # 5 minutes

def fetch_releases():
    url = f"{JIRA_URL}/rest/api/3/search"
    jql = "fixVersion IS NOT EMPTY"

    response = requests.get(
        url,
        params={"jql": jql, "maxResults": 50},
        auth=HTTPBasicAuth(EMAIL, API_TOKEN)
    )

    return response.json()["issues"]

def get_releases_cached():
    now = time.time()
    if cache["data"] is None or (now - cache["timestamp"] > CACHE_SECONDS):
        cache["data"] = fetch_releases()
        cache["timestamp"] = now
    return cache["data"]

@app.route("/")
def index():
    issues = get_releases_cached()
    return render_template("index.html", issues=issues)

@app.route("/health")
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    app.run()
