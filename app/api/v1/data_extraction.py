from fastapi import APIRouter, HTTPException, Depends
from typing import Optional, List, Dict, Any
import httpx
import asyncio
from datetime import datetime

from app.api.dependencies import get_current_active_user
from app.services.data_extraction.github import fetch_github_repos
from app.services.data_extraction.codechef import fetch_codechef_stats
from app.services.data_extraction.linkedin import fetch_linkedin_profile
from app.services.data_extraction.leetcode import fetch_leetcode_stats
from app.services.data_extraction.hackerrank import fetch_hackerrank_stats
from app.schemas.data_extraction import (
    ExtractRequest, ExtractResponse, GitHubExtractResponse, 
    CodeChefExtractResponse, LinkedInExtractResponse, LeetCodeExtractResponse,
    HackerRankExtractResponse, HealthResponse,
    GitHubRepo, LinkedInProfile, CodeChefStats, LeetCodeStats, HackerRankStats
)

router = APIRouter(prefix="/data-extraction", tags=["data-extraction"])


@router.post("/extract", response_model=ExtractResponse)
async def extract_profile_data(
    request: ExtractRequest,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Extract profile data from LinkedIn, GitHub, and CodeChef URLs
    """
    if not any([request.linkedin_url, request.github_url, request.codechef_url, request.leetcode_url, request.hackerrank_url]):
        raise HTTPException(
            status_code=400, 
            detail="At least one URL (LinkedIn, GitHub, CodeChef, LeetCode, or HackerRank) must be provided"
        )
    
    async with httpx.AsyncClient(timeout=30) as client:
        tasks = []
        
        # Prepare tasks for parallel execution
        if request.linkedin_url:
            tasks.append(fetch_linkedin_profile(request.linkedin_url))
        else:
            tasks.append(asyncio.create_task(asyncio.sleep(0)))
            
        if request.github_url:
            tasks.append(fetch_github_repos(request.github_url, client))
        else:
            tasks.append(asyncio.create_task(asyncio.sleep(0)))
            
        if request.codechef_url:
            tasks.append(fetch_codechef_stats(request.codechef_url, client))
        else:
            tasks.append(asyncio.create_task(asyncio.sleep(0)))
            
        if request.leetcode_url:
            tasks.append(fetch_leetcode_stats(request.leetcode_url, client))
        else:
            tasks.append(asyncio.create_task(asyncio.sleep(0)))
            
        if request.hackerrank_url:
            tasks.append(fetch_hackerrank_stats(request.hackerrank_url, client))
        else:
            tasks.append(asyncio.create_task(asyncio.sleep(0)))
        
        # Execute all tasks in parallel
        linkedin_res, github_res, codechef_res, leetcode_res, hackerrank_res = await asyncio.gather(*tasks)
    
    # Convert to Pydantic models
    linkedin_data = None
    if linkedin_res:
        linkedin_data = LinkedInProfile(**linkedin_res)
    
    github_data = []
    if github_res:
        github_data = [GitHubRepo(**repo) for repo in github_res]
    
    codechef_data = None
    if codechef_res:
        codechef_data = CodeChefStats(**codechef_res)
    
    leetcode_data = None
    if leetcode_res:
        leetcode_data = LeetCodeStats(**leetcode_res)
    
    hackerrank_data = None
    if hackerrank_res:
        hackerrank_data = HackerRankStats(**hackerrank_res)
    
    return ExtractResponse(
        linkedin=linkedin_data,
        github_repos=github_data,
        codechef=codechef_data,
        leetcode=leetcode_data,
        hackerrank=hackerrank_data,
        extracted_at=datetime.utcnow().isoformat()
    )


@router.post("/extract-github", response_model=GitHubExtractResponse)
async def extract_github_data(
    github_url: str,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Extract GitHub repository data for a user
    """
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            repos_data = await fetch_github_repos(github_url, client)
            repos = [GitHubRepo(**repo) for repo in repos_data]
            return GitHubExtractResponse(
                github_url=github_url,
                repositories=repos,
                total_repos=len(repos)
            )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error extracting GitHub data: {str(e)}")


@router.post("/extract-codechef", response_model=CodeChefExtractResponse)
async def extract_codechef_data(
    codechef_url: str,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Extract CodeChef statistics for a user
    """
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            stats_data = await fetch_codechef_stats(codechef_url, client)
            if not stats_data:
                raise HTTPException(status_code=404, detail="CodeChef profile not found or not accessible")
            stats = CodeChefStats(**stats_data)
            return CodeChefExtractResponse(
                codechef_url=codechef_url,
                stats=stats
            )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error extracting CodeChef data: {str(e)}")


@router.post("/extract-linkedin", response_model=LinkedInExtractResponse)
async def extract_linkedin_data(
    linkedin_url: str,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Extract LinkedIn profile data for a user
    """
    try:
        profile_data = await fetch_linkedin_profile(linkedin_url)
        if not profile_data:
            raise HTTPException(status_code=404, detail="LinkedIn profile not found or not accessible")
        profile = LinkedInProfile(**profile_data)
        return LinkedInExtractResponse(
            linkedin_url=linkedin_url,
            profile=profile
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error extracting LinkedIn data: {str(e)}")


@router.post("/extract-leetcode", response_model=LeetCodeExtractResponse)
async def extract_leetcode_data(
    leetcode_url: str,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Extract LeetCode statistics for a user
    """
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            stats_data = await fetch_leetcode_stats(leetcode_url, client)
            if not stats_data:
                raise HTTPException(status_code=404, detail="LeetCode profile not found or not accessible")
            stats = LeetCodeStats(**stats_data)
            return LeetCodeExtractResponse(
                leetcode_url=leetcode_url,
                stats=stats
            )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error extracting LeetCode data: {str(e)}")


@router.post("/extract-hackerrank", response_model=HackerRankExtractResponse)
async def extract_hackerrank_data(
    hackerrank_url: str,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Extract HackerRank statistics for a user
    """
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            stats_data = await fetch_hackerrank_stats(hackerrank_url, client)
            if not stats_data:
                raise HTTPException(status_code=404, detail="HackerRank profile not found or not accessible")
            stats = HackerRankStats(**stats_data)
            return HackerRankExtractResponse(
                hackerrank_url=hackerrank_url,
                stats=stats
            )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error extracting HackerRank data: {str(e)}")


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check for data extraction service
    """
    return HealthResponse(
        status="healthy",
        service="data-extraction",
        available_extractors=["github", "codechef", "linkedin", "leetcode", "hackerrank"]
    )
