"""GitHub API bilan gaplashadigan bitta funksiya. Token GH_TOKEN o'zgaruvchisidan olinadi."""

import json
import os
import urllib.request


def call(path, data=None):
    """Shu repo bo'yicha so'rov: data berilmasa o'qiydi (GET), berilsa yuboradi (POST)."""
    request = urllib.request.Request(
        f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}/{path}",
        data=None if data is None else json.dumps(data).encode(),
        headers={
            "Authorization": f"Bearer {os.environ['GH_TOKEN']}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2026-03-10",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)
