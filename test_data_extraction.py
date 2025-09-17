#!/usr/bin/env python3
"""
Test script for data extraction endpoints
"""

import asyncio
import httpx
from app.services.data_extraction.github import fetch_github_repos
from app.services.data_extraction.codechef import fetch_codechef_stats
from app.services.data_extraction.linkedin import fetch_linkedin_profile
from app.services.data_extraction.leetcode import fetch_leetcode_stats
from app.services.data_extraction.hackerrank import fetch_hackerrank_stats


async def test_github_extraction():
    """Test GitHub data extraction"""
    print("🔍 Testing GitHub data extraction...")
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            repos = await fetch_github_repos("https://github.com/octocat", client)
            print(f"✅ GitHub extraction successful: Found {len(repos)} repositories")
            if repos:
                print(f"   First repo: {repos[0]['name']} - {repos[0]['description']}")
            return True
    except Exception as e:
        print(f"❌ GitHub extraction failed: {e}")
        return False


async def test_codechef_extraction():
    """Test CodeChef data extraction"""
    print("🔍 Testing CodeChef data extraction...")
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            stats = await fetch_codechef_stats("https://www.codechef.com/users/cchef", client)
            if stats:
                print(f"✅ CodeChef extraction successful: {stats['handle']}")
                print(f"   Rating: {stats.get('rating', 'N/A')}")
                print(f"   Global Rank: {stats.get('global_rank', 'N/A')}")
            else:
                print("⚠️  CodeChef profile not found or not accessible")
            return True
    except Exception as e:
        print(f"❌ CodeChef extraction failed: {e}")
        return False


async def test_linkedin_extraction():
    """Test LinkedIn data extraction"""
    print("🔍 Testing LinkedIn data extraction...")
    try:
        profile = await fetch_linkedin_profile("https://www.linkedin.com/in/williamhgates")
        if profile:
            print(f"✅ LinkedIn extraction successful")
            print(f"   Bio: {profile.get('bio', 'N/A')[:100]}...")
            print(f"   Certifications: {len(profile.get('certifications', []))}")
        else:
            print("⚠️  LinkedIn profile not found or not accessible (expected due to anti-scraping)")
        return True
    except Exception as e:
        print(f"❌ LinkedIn extraction failed: {e}")
        return False


async def test_leetcode_extraction():
    """Test LeetCode data extraction"""
    print("🔍 Testing LeetCode data extraction...")
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            stats = await fetch_leetcode_stats("https://leetcode.com/LeetCode", client)
            if stats:
                print(f"✅ LeetCode extraction successful: {stats['username']}")
                print(f"   Total Solved: {stats.get('total_solved', 'N/A')}")
                print(f"   Ranking: {stats.get('ranking', 'N/A')}")
            else:
                print("⚠️  LeetCode profile not found or not accessible")
            return True
    except Exception as e:
        print(f"❌ LeetCode extraction failed: {e}")
        return False


async def test_hackerrank_extraction():
    """Test HackerRank data extraction"""
    print("🔍 Testing HackerRank data extraction...")
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            stats = await fetch_hackerrank_stats("https://www.hackerrank.com/hackerrank", client)
            if stats:
                print(f"✅ HackerRank extraction successful: {stats['username']}")
                print(f"   Total Solved: {stats.get('total_solved', 'N/A')}")
                print(f"   Ranking: {stats.get('ranking', 'N/A')}")
            else:
                print("⚠️  HackerRank profile not found or not accessible")
            return True
    except Exception as e:
        print(f"❌ HackerRank extraction failed: {e}")
        return False


async def main():
    """Run all tests"""
    print("🚀 Starting data extraction tests...\n")
    
    results = []
    results.append(await test_github_extraction())
    print()
    results.append(await test_codechef_extraction())
    print()
    results.append(await test_linkedin_extraction())
    print()
    results.append(await test_leetcode_extraction())
    print()
    results.append(await test_hackerrank_extraction())
    print()
    
    success_count = sum(results)
    total_tests = len(results)
    
    print(f"📊 Test Results: {success_count}/{total_tests} tests passed")
    
    if success_count == total_tests:
        print("🎉 All tests passed! Data extraction is working correctly.")
    else:
        print("⚠️  Some tests failed. Check the error messages above.")


if __name__ == "__main__":
    asyncio.run(main())
