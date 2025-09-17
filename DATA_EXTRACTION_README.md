# Data Extraction API

This document describes the data extraction functionality integrated into the InternMatch backend API.

## Overview

The data extraction service allows users to automatically extract profile data from professional platforms like GitHub, CodeChef, and LinkedIn. This data can be used to enhance user profiles and provide better matching capabilities.

## Features

### 🔗 GitHub Data Extraction
- **Repositories**: Name, description, live links, stars, forks
- **Languages**: Primary programming languages used
- **Topics**: Repository tags and topics
- **API Integration**: Uses GitHub API with optional token for higher rate limits

### 🏆 CodeChef Data Extraction
- **Rankings**: Global rank, country rank
- **Statistics**: Solved problems count, rating, highest rating
- **Certificates**: Achievement certificates
- **Web Scraping**: Extracts data from public profile pages

### 💼 LinkedIn Data Extraction
- **Basic Info**: Name, headline, bio
- **Certifications**: Professional certifications
- **Achievements**: Career achievements
- ⚠️ **Limited Functionality**: Due to anti-scraping measures

### 🧮 LeetCode Data Extraction
- **Problem Solving**: Easy, medium, hard problems solved
- **Rankings**: Global ranking, contest ranking
- **Statistics**: Acceptance rate, total submissions
- **Streaks**: Current and longest solving streaks
- **Web Scraping**: Extracts data from public profile pages

### 🎯 HackerRank Data Extraction
- **Problem Solving**: Total problems solved
- **Rankings**: Global ranking, contest ranking
- **Badges**: Achievement badges and certificates
- **Skills**: Programming skills and domains
- **Streaks**: Current and longest solving streaks
- **Web Scraping**: Extracts data from public profile pages

## API Endpoints

### Extract All Profile Data
```http
POST /api/v1/data-extraction/extract
Content-Type: application/json
Authorization: Bearer <token>

{
  "linkedin_url": "https://www.linkedin.com/in/username/",
  "github_url": "https://github.com/username",
  "codechef_url": "https://www.codechef.com/users/username",
  "leetcode_url": "https://leetcode.com/username",
  "hackerrank_url": "https://www.hackerrank.com/username"
}
```

**Response:**
```json
{
  "linkedin": {
    "bio": "Profile bio/headline",
    "certifications": ["Cert 1", "Cert 2"],
    "achievements": ["Achievement 1", "Achievement 2"]
  },
  "github_repos": [
    {
      "name": "repo-name",
      "description": "Repository description",
      "html_url": "https://github.com/user/repo",
      "live_link": "https://live-demo.com",
      "stargazers_count": 100,
      "forks_count": 50,
      "language": "Python",
      "topics": ["topic1", "topic2"]
    }
  ],
  "codechef": {
    "handle": "username",
    "rating": 1500,
    "stars": "3★",
    "highest_rating": 1800,
    "global_rank": 1000,
    "country_rank": 100,
    "solved_count": 50,
    "certificates": ["Certificate 1", "Certificate 2"]
  },
  "leetcode": {
    "username": "username",
    "total_solved": 150,
    "easy_solved": 50,
    "medium_solved": 80,
    "hard_solved": 20,
    "ranking": 5000,
    "acceptance_rate": 85.5,
    "contest_ranking": 1000,
    "total_submissions": 300,
    "current_streak": 15,
    "longest_streak": 30
  },
  "hackerrank": {
    "username": "username",
    "total_solved": 100,
    "ranking": 2000,
    "contest_ranking": 500,
    "badges": ["Problem Solving", "Python", "SQL"],
    "skills": ["Python", "JavaScript", "SQL", "Algorithms"],
    "current_streak": 10,
    "longest_streak": 25,
    "contests_participated": 5,
    "total_score": 1500
  },
  "extracted_at": "2024-01-01T12:00:00Z"
}
```

### Extract GitHub Data Only
```http
POST /api/v1/data-extraction/extract-github
Content-Type: application/json
Authorization: Bearer <token>

{
  "github_url": "https://github.com/username"
}
```

### Extract CodeChef Data Only
```http
POST /api/v1/data-extraction/extract-codechef
Content-Type: application/json
Authorization: Bearer <token>

{
  "codechef_url": "https://www.codechef.com/users/username"
}
```

### Extract LinkedIn Data Only
```http
POST /api/v1/data-extraction/extract-linkedin
Content-Type: application/json
Authorization: Bearer <token>

{
  "linkedin_url": "https://www.linkedin.com/in/username/"
}
```

### Extract LeetCode Data Only
```http
POST /api/v1/data-extraction/extract-leetcode
Content-Type: application/json
Authorization: Bearer <token>

{
  "leetcode_url": "https://leetcode.com/username"
}
```

### Extract HackerRank Data Only
```http
POST /api/v1/data-extraction/extract-hackerrank
Content-Type: application/json
Authorization: Bearer <token>

{
  "hackerrank_url": "https://www.hackerrank.com/username"
}
```

### Health Check
```http
GET /api/v1/data-extraction/health
```

## Authentication

All data extraction endpoints require authentication. Include the JWT token in the Authorization header:

```http
Authorization: Bearer <your-jwt-token>
```

## Error Handling

The API returns appropriate HTTP status codes:

- **200**: Success
- **400**: Bad Request (invalid URL, missing required fields)
- **401**: Unauthorized (invalid or missing token)
- **404**: Profile not found or not accessible
- **500**: Internal server error

## Rate Limits

- **GitHub**: 60 requests/hour without token, 5000 requests/hour with token
- **CodeChef**: No official rate limit, but be respectful
- **LinkedIn**: Limited due to anti-scraping measures
- **LeetCode**: No official rate limit, but be respectful
- **HackerRank**: No official rate limit, but be respectful

## Configuration

The data extraction service uses the following environment variables:

```env
# Optional: GitHub token for higher rate limits
GITHUB_TOKEN=your_github_token

# Optional: LinkedIn APIs (paid services)
LEADMAGIC_API_KEY=your_leadmagic_api_key
PROXYCURL_API_KEY=your_proxycurl_api_key

# Request timeout (default: 30 seconds)
REQUEST_TIMEOUT_SECONDS=30
```

## Testing

Run the test script to verify data extraction functionality:

```bash
cd backend
python3 test_data_extraction.py
```

## Integration with User Profiles

The extracted data can be integrated with user profiles in several ways:

1. **Automatic Profile Enhancement**: Use extracted data to populate user profile fields
2. **Skill Matching**: Use GitHub languages and CodeChef skills for better matching
3. **Achievement Tracking**: Store and display professional achievements
4. **Portfolio Building**: Use GitHub repositories to build user portfolios

## Example Integration

```python
# In your user profile completion endpoint
async def complete_profile_with_extraction(profile_data: ProfileCompletion):
    # Extract data from provided URLs
    if profile_data.github_url:
        github_data = await fetch_github_repos(profile_data.github_url, client)
        # Store GitHub data in user profile
    
    if profile_data.codechef_url:
        codechef_data = await fetch_codechef_stats(profile_data.codechef_url, client)
        # Store CodeChef data in user profile
    
    # Complete the profile with extracted data
    # ...
```

## Troubleshooting

### LinkedIn Data Not Extracting
- LinkedIn blocks most automated scraping attempts
- Consider using paid APIs like LeadMagic or Proxycurl
- Check server logs for specific error messages

### GitHub Rate Limiting
- Get a GitHub token and set `GITHUB_TOKEN` environment variable
- Implement caching to reduce API calls
- Consider using webhooks for real-time updates

### CodeChef Data Issues
- Some profiles may not have public ranks or certificates
- The service handles missing data gracefully
- Check if the profile URL is correct and public

### LeetCode Data Issues
- Some profiles may not have public rankings or contest data
- The service handles missing data gracefully
- Check if the profile URL is correct and public

### HackerRank Data Issues
- Some profiles may not have public rankings or badges
- The service handles missing data gracefully
- Check if the profile URL is correct and public

## Security Considerations

- All extracted data is validated and sanitized
- URLs are validated before processing
- Rate limiting is implemented to prevent abuse
- Authentication is required for all endpoints
- Sensitive data is not logged or stored unnecessarily

## Future Enhancements

- **Caching**: Implement Redis caching for frequently accessed profiles
- **Batch Processing**: Support for extracting multiple profiles at once
- **Webhooks**: Real-time updates when profiles change
- **More Platforms**: Support for additional coding platforms
- **AI Integration**: Use extracted data for AI-powered matching
