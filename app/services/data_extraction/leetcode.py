from typing import Optional
import re
import httpx
from bs4 import BeautifulSoup, Tag


INT_RE = re.compile(r"(\d+)")
NUMBER_WITH_COMMAS_RE = re.compile(r"(\d{1,3}(?:,\d{3})*|\d+)")


def parse_leetcode_username_from_url(url: str) -> Optional[str]:
    """Extract LeetCode username from URL"""
    url = url.strip()
    if not url.lower().startswith(("http://", "https://")):
        url = f"https://{url}"
    
    # Handle different LeetCode URL formats
    leetcode_patterns = [
        r"^https?://(www\.)?leetcode\.com/([A-Za-z0-9_-]+)/?$",
        r"^https?://(www\.)?leetcode\.com/u/([A-Za-z0-9_-]+)/?$",
        r"^https?://(www\.)?leetcode\.com/profile/([A-Za-z0-9_-]+)/?$"
    ]
    
    for pattern in leetcode_patterns:
        match = re.match(pattern, url, re.IGNORECASE)
        if match:
            username = match.group(2)
            if username.lower() not in {"problems", "contest", "discuss", "explore", "playground"}:
                return username
    
    raise ValueError("Invalid LeetCode URL. Expected leetcode.com/<username> or leetcode.com/u/<username>")


def _parse_int(text: str) -> Optional[int]:
    if not text:
        return None
    m = NUMBER_WITH_COMMAS_RE.search(text)
    if not m:
        return None
    try:
        return int(m.group(1).replace(",", ""))
    except ValueError:
        return None


def _extract_text_by_class(soup: BeautifulSoup, class_names: list[str]) -> Optional[str]:
    for cls in class_names:
        el = soup.select_one(f".{cls}")
        if el and el.get_text(strip=True):
            return el.get_text(strip=True)
    return None


def _extract_int_near_text(soup: BeautifulSoup, label_keywords: list[str]) -> Optional[int]:
    text = soup.get_text(" ", strip=True)
    for kw in label_keywords:
        m = re.search(rf"{re.escape(kw)}\D*(\d+)", text, flags=re.IGNORECASE)
        if m:
            return int(m.group(1))
    return None


def _extract_rank_by_label(soup: BeautifulSoup, labels: list[str]) -> Optional[int]:
    selectors = [
        "span.ranking", "div.ranking", "li.ranking strong",
        "span.rank", "div.rank", "li.rank strong",
        "div.ranking-container span strong",
    ]
    for sel in selectors:
        el = soup.select_one(sel)
        if el and el.get_text(strip=True):
            val = _parse_int(el.get_text(" ", strip=True))
            if val is not None:
                return val

    pattern = re.compile("|".join([re.escape(l) for l in labels]), re.IGNORECASE)
    for label_node in soup.find_all(string=pattern):
        parent: Optional[Tag] = label_node.parent
        if isinstance(parent, Tag):
            val = _parse_int(parent.get_text(" ", strip=True))
            if val is not None:
                return val
            for sub in parent.find_all(["strong", "b", "span", "div"], limit=5):
                val = _parse_int(sub.get_text(" ", strip=True))
                if val is not None:
                    return val
            sib = parent.next_sibling
            hops = 0
            while sib is not None and hops < 5:
                if isinstance(sib, Tag):
                    val = _parse_int(sib.get_text(" ", strip=True))
                    if val is not None:
                        return val
                sib = sib.next_sibling
                hops += 1
        grand = parent.parent if isinstance(parent, Tag) else None
        if isinstance(grand, Tag):
            val = _parse_int(grand.get_text(" ", strip=True))
            if val is not None:
                return val
            for sub in grand.find_all(["strong", "b", "span", "div"], limit=8):
                val = _parse_int(sub.get_text(" ", strip=True))
                if val is not None:
                    return val

    page_text = soup.get_text(" ", strip=True)
    for kw in labels:
        m = re.search(rf"{re.escape(kw)}(.{{0,80}}?)((?:\d{{1,3}}(?:,\d{{3}})*|\d+))", page_text, flags=re.IGNORECASE)
        if m:
            return _parse_int(m.group(2))
    return None


async def fetch_leetcode_stats(leetcode_url: str, client: httpx.AsyncClient) -> Optional[dict]:
    """Fetch LeetCode statistics for a user"""
    username = parse_leetcode_username_from_url(leetcode_url)
    try:
        # Try the profile page first
        profile_url = f"https://leetcode.com/{username}/"
        resp = await client.get(
            profile_url,
            headers={
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
                "Accept-Language": "en-US,en;q=0.9",
                "Referer": "https://leetcode.com/",
            },
        )
        
        if resp.status_code == 404:
            # Try alternative URL format
            alt_url = f"https://leetcode.com/u/{username}/"
            resp = await client.get(
                alt_url,
                headers={
                    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
                    "Accept-Language": "en-US,en;q=0.9",
                    "Referer": "https://leetcode.com/",
                },
            )
            
        if resp.status_code == 404:
            return None
        resp.raise_for_status()
    except httpx.HTTPError:
        return None

    soup = BeautifulSoup(resp.text, "lxml")

    # Extract basic stats
    solved_easy = _extract_int_near_text(soup, ["Easy", "easy"]) or 0
    solved_medium = _extract_int_near_text(soup, ["Medium", "medium"]) or 0
    solved_hard = _extract_int_near_text(soup, ["Hard", "hard"]) or 0
    total_solved = solved_easy + solved_medium + solved_hard

    # Try to extract ranking
    ranking = _extract_rank_by_label(soup, ["Ranking", "Rank", "Global Rank"])
    
    # Try to extract acceptance rate
    acceptance_rate = None
    acceptance_text = _extract_text_by_class(soup, ["acceptance-rate", "acceptance"])
    if acceptance_text:
        m = re.search(r"(\d+(?:\.\d+)?)%", acceptance_text)
        if m:
            acceptance_rate = float(m.group(1))

    # Try to extract contest ranking
    contest_ranking = _extract_int_near_text(soup, ["Contest Rating", "Contest ranking", "Contest rank"])
    
    # Try to extract submission stats
    total_submissions = _extract_int_near_text(soup, ["Total Submissions", "Submissions", "Total submissions"])
    
    # Try to extract streak information
    current_streak = _extract_int_near_text(soup, ["Current Streak", "Streak", "Current streak"])
    longest_streak = _extract_int_near_text(soup, ["Longest Streak", "Longest streak", "Max Streak"])

    return {
        "username": username,
        "total_solved": total_solved,
        "easy_solved": solved_easy,
        "medium_solved": solved_medium,
        "hard_solved": solved_hard,
        "ranking": ranking,
        "acceptance_rate": acceptance_rate,
        "contest_ranking": contest_ranking,
        "total_submissions": total_submissions,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
    }
