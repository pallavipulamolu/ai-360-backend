from typing import Optional
import re
import httpx
from bs4 import BeautifulSoup, Tag


INT_RE = re.compile(r"(\d+)")
NUMBER_WITH_COMMAS_RE = re.compile(r"(\d{1,3}(?:,\d{3})*|\d+)")


def parse_hackerrank_username_from_url(url: str) -> Optional[str]:
    """Extract HackerRank username from URL"""
    url = url.strip()
    if not url.lower().startswith(("http://", "https://")):
        url = f"https://{url}"
    
    # Handle different HackerRank URL formats
    hackerrank_patterns = [
        r"^https?://(www\.)?hackerrank\.com/([A-Za-z0-9_-]+)/?$",
        r"^https?://(www\.)?hackerrank\.com/profile/([A-Za-z0-9_-]+)/?$"
    ]
    
    for pattern in hackerrank_patterns:
        match = re.match(pattern, url, re.IGNORECASE)
        if match:
            username = match.group(2)
            if username.lower() not in {"dashboard", "challenges", "leaderboard", "contests", "jobs", "community"}:
                return username
    
    raise ValueError("Invalid HackerRank URL. Expected hackerrank.com/<username> or hackerrank.com/profile/<username>")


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
        "span.leaderboard-position", "div.leaderboard-position"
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


async def fetch_hackerrank_stats(hackerrank_url: str, client: httpx.AsyncClient) -> Optional[dict]:
    """Fetch HackerRank statistics for a user"""
    username = parse_hackerrank_username_from_url(hackerrank_url)
    try:
        # Try the profile page first
        profile_url = f"https://www.hackerrank.com/{username}"
        resp = await client.get(
            profile_url,
            headers={
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
                "Accept-Language": "en-US,en;q=0.9",
                "Referer": "https://www.hackerrank.com/",
            },
        )
        
        if resp.status_code == 404:
            # Try alternative URL format
            alt_url = f"https://www.hackerrank.com/profile/{username}"
            resp = await client.get(
                alt_url,
                headers={
                    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
                    "Accept-Language": "en-US,en;q=0.9",
                    "Referer": "https://www.hackerrank.com/",
                },
            )
            
        if resp.status_code == 404:
            return None
        resp.raise_for_status()
    except httpx.HTTPError:
        return None

    soup = BeautifulSoup(resp.text, "lxml")

    # Extract basic stats
    total_solved = _extract_int_near_text(soup, ["Problems Solved", "Challenges Solved", "Solved"])
    
    # Try to extract ranking
    ranking = _extract_rank_by_label(soup, ["Ranking", "Rank", "Global Rank", "Leaderboard Position"])
    
    # Try to extract contest ranking
    contest_ranking = _extract_int_near_text(soup, ["Contest Rating", "Contest ranking", "Contest rank"])
    
    # Try to extract badges/certificates
    badges = []
    badge_elements = soup.find_all("div", class_=re.compile(r"badge|certificate|achievement"))
    for badge in badge_elements:
        badge_text = badge.get_text(strip=True)
        if badge_text and len(badge_text) > 0:
            badges.append(badge_text)
    
    # Try to extract skill levels
    skills = []
    skill_elements = soup.find_all("div", class_=re.compile(r"skill|language|domain"))
    for skill in skill_elements:
        skill_text = skill.get_text(strip=True)
        if skill_text and len(skill_text) > 0 and skill_text not in skills:
            skills.append(skill_text)
    
    # Try to extract streak information
    current_streak = _extract_int_near_text(soup, ["Current Streak", "Streak", "Current streak"])
    longest_streak = _extract_int_near_text(soup, ["Longest Streak", "Longest streak", "Max Streak"])
    
    # Try to extract contest participation
    contests_participated = _extract_int_near_text(soup, ["Contests Participated", "Contests", "Participated"])
    
    # Try to extract score
    total_score = _extract_int_near_text(soup, ["Total Score", "Score", "Points"])

    return {
        "username": username,
        "total_solved": total_solved,
        "ranking": ranking,
        "contest_ranking": contest_ranking,
        "badges": badges[:10],  # Limit to first 10 badges
        "skills": skills[:20],  # Limit to first 20 skills
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "contests_participated": contests_participated,
        "total_score": total_score,
    }
