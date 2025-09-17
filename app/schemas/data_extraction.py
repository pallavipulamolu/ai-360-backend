from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Dict, Any
from datetime import datetime


class ExtractRequest(BaseModel):
    linkedin_url: Optional[str] = Field(default=None, description="LinkedIn profile URL")
    github_url: Optional[str] = Field(default=None, description="GitHub profile URL")
    codechef_url: Optional[str] = Field(default=None, description="CodeChef profile URL")
    leetcode_url: Optional[str] = Field(default=None, description="LeetCode profile URL")
    hackerrank_url: Optional[str] = Field(default=None, description="HackerRank profile URL")

    @field_validator("linkedin_url", mode="before")
    @classmethod
    def validate_linkedin_url(cls, v):
        if v in (None, ""):
            return None
        # Basic URL validation
        if not v.startswith(("http://", "https://")):
            v = f"https://{v}"
        if "linkedin.com" not in v.lower():
            raise ValueError("Invalid LinkedIn URL")
        return v

    @field_validator("github_url", mode="before")
    @classmethod
    def validate_github_url(cls, v):
        if v in (None, ""):
            return None
        # Basic URL validation
        if not v.startswith(("http://", "https://")):
            v = f"https://{v}"
        if "github.com" not in v.lower():
            raise ValueError("Invalid GitHub URL")
        return v

    @field_validator("codechef_url", mode="before")
    @classmethod
    def validate_codechef_url(cls, v):
        if v in (None, ""):
            return None
        # Basic URL validation
        if not v.startswith(("http://", "https://")):
            v = f"https://{v}"
        if "codechef.com" not in v.lower():
            raise ValueError("Invalid CodeChef URL")
        return v

    @field_validator("leetcode_url", mode="before")
    @classmethod
    def validate_leetcode_url(cls, v):
        if v in (None, ""):
            return None
        # Basic URL validation
        if not v.startswith(("http://", "https://")):
            v = f"https://{v}"
        if "leetcode.com" not in v.lower():
            raise ValueError("Invalid LeetCode URL")
        return v

    @field_validator("hackerrank_url", mode="before")
    @classmethod
    def validate_hackerrank_url(cls, v):
        if v in (None, ""):
            return None
        # Basic URL validation
        if not v.startswith(("http://", "https://")):
            v = f"https://{v}"
        if "hackerrank.com" not in v.lower():
            raise ValueError("Invalid HackerRank URL")
        return v


class GitHubRepo(BaseModel):
    name: str
    description: Optional[str] = None
    html_url: str
    live_link: Optional[str] = None
    stargazers_count: int = 0
    forks_count: int = 0
    language: Optional[str] = None
    topics: List[str] = []


class LinkedInProfile(BaseModel):
    bio: Optional[str] = None
    certifications: List[str] = []
    achievements: List[str] = []


class CodeChefStats(BaseModel):
    handle: str
    rating: Optional[int] = None
    stars: Optional[str] = None
    highest_rating: Optional[int] = None
    global_rank: Optional[int] = None
    country_rank: Optional[int] = None
    solved_count: Optional[int] = None
    certificates: List[str] = []


class LeetCodeStats(BaseModel):
    username: str
    total_solved: Optional[int] = None
    easy_solved: Optional[int] = None
    medium_solved: Optional[int] = None
    hard_solved: Optional[int] = None
    ranking: Optional[int] = None
    acceptance_rate: Optional[float] = None
    contest_ranking: Optional[int] = None
    total_submissions: Optional[int] = None
    current_streak: Optional[int] = None
    longest_streak: Optional[int] = None


class HackerRankStats(BaseModel):
    username: str
    total_solved: Optional[int] = None
    ranking: Optional[int] = None
    contest_ranking: Optional[int] = None
    badges: List[str] = []
    skills: List[str] = []
    current_streak: Optional[int] = None
    longest_streak: Optional[int] = None
    contests_participated: Optional[int] = None
    total_score: Optional[int] = None


class ExtractResponse(BaseModel):
    linkedin: Optional[LinkedInProfile] = None
    github_repos: List[GitHubRepo] = []
    codechef: Optional[CodeChefStats] = None
    leetcode: Optional[LeetCodeStats] = None
    hackerrank: Optional[HackerRankStats] = None
    extracted_at: str


class GitHubExtractResponse(BaseModel):
    github_url: str
    repositories: List[GitHubRepo]
    total_repos: int


class CodeChefExtractResponse(BaseModel):
    codechef_url: str
    stats: CodeChefStats


class LinkedInExtractResponse(BaseModel):
    linkedin_url: str
    profile: LinkedInProfile


class LeetCodeExtractResponse(BaseModel):
    leetcode_url: str
    stats: LeetCodeStats


class HackerRankExtractResponse(BaseModel):
    hackerrank_url: str
    stats: HackerRankStats


class HealthResponse(BaseModel):
    status: str
    service: str
    available_extractors: List[str]
