from typing import List, Optional
import httpx
from app.core.config import settings


GITHUB_API_BASE = "https://api.github.com"


def _build_github_headers(token: Optional[str]) -> dict:
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "internmatch/1.0",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def parse_github_username_from_url(url: str) -> Optional[str]:
    """Extract GitHub username from URL"""
    import re
    url = url.strip()
    if not url.lower().startswith(("http://", "https://")):
        url = f"https://{url}"
    
    github_regex = re.compile(r"^https?://(www\.)?github\.com/([A-Za-z0-9-]+)/?", re.IGNORECASE)
    match = github_regex.match(url)
    if not match:
        raise ValueError("Invalid GitHub URL. Expected github.com/<username>.")
    
    username = match.group(2)
    if username.lower() in {"orgs", "topics", "collections", "explore"}:
        raise ValueError("Provide a direct GitHub user URL like github.com/<username>.")
    return username


async def fetch_github_repos(github_url: str, client: httpx.AsyncClient, token_override: Optional[str] = None) -> List[dict]:
    """Fetch GitHub repositories for a user"""
    username = parse_github_username_from_url(github_url)
    headers = _build_github_headers(token_override or getattr(settings, 'github_token', None))

    repos_resp = await client.get(
        f"{GITHUB_API_BASE}/users/{username}/repos",
        params={"per_page": 100, "type": "owner", "sort": "updated", "direction": "desc"},
        headers=headers,
        timeout=30,
    )
    repos_resp.raise_for_status()
    repos = repos_resp.json()

    results = []
    for r in repos:
        topics = r.get("topics") or []
        repo = {
            "name": r.get("name"),
            "description": r.get("description"),
            "html_url": r.get("html_url"),
            "live_link": r.get("homepage") or None,
            "stargazers_count": int(r.get("stargazers_count") or 0),
            "forks_count": int(r.get("forks_count") or 0),
            "language": r.get("language") or None,
            "topics": topics,
        }
        results.append(repo)

    return results
