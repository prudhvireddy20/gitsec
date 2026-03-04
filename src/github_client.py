"""
GitHub API Client for fetching repository metadata.
"""
import os
from typing import Dict, List, Optional, Any
import requests
from datetime import datetime, timedelta
import json
import time


class GitHubClient:
    """Client for interacting with GitHub's REST API v3."""
    
    def __init__(self, token: Optional[str] = None):
        """
        Initialize GitHub client.
        
        Args:
            token: GitHub personal access token (optional, for higher rate limits)
        """
        self.base_url = "https://api.github.com"
        self.token = token or os.getenv("GITHUB_TOKEN")
        self.headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "GitSecAgent/2.0"
        }
        if self.token:
            self.headers["Authorization"] = f"token {self.token}"
        
        # Rate limit tracking
        self.rate_limit_remaining = 60 if not token else 5000
        self.rate_limit_reset = None
        self.requests_made = 0
        self.last_request_time = None
    
    def _make_request(self, endpoint: str, params: Optional[Dict] = None) -> Optional[Dict]:
        """
        Make HTTP request to GitHub API with rate limit handling.
        
        Args:
            endpoint: API endpoint
            params: Query parameters
            
        Returns:
            JSON response or None if request fails
        """
        try:
            # Check if should throttle
            if self.should_throttle():
                reset_time = self._get_reset_time()
                wait_seconds = (reset_time - datetime.utcnow()).total_seconds()
                if wait_seconds > 0:
                    print(f"⚠ Rate limit approaching, waiting {int(wait_seconds)}s...")
                    time.sleep(min(wait_seconds, 60))  # Max 60s wait
            
            url = f"{self.base_url}{endpoint}"
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            
            # Update rate limit info from response headers
            if "X-RateLimit-Remaining" in response.headers:
                self.rate_limit_remaining = int(response.headers["X-RateLimit-Remaining"])
                self.rate_limit_reset = int(response.headers.get("X-RateLimit-Reset", 0))
            
            response.raise_for_status()
            self.requests_made += 1
            self.last_request_time = datetime.utcnow()
            return response.json()
        
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 403:
                # Could be rate limit or access issue
                print(f"Access Error (403): {e}")
            else:
                print(f"HTTP Error: {e}")
            return None
        except requests.exceptions.RequestException as e:
            print(f"API Error: {e}")
            return None
    
    def search_repositories(self, query: str, sort: str = "stars", per_page: int = 100) -> Optional[List[Dict]]:
        """
        Search repositories by query.
        
        Args:
            query: Search query string
            sort: Sort order (stars, forks, updated)
            per_page: Results per page (max 100)
            
        Returns:
            List of repository objects
        """
        params = {
            "q": query,
            "sort": sort,
            "per_page": min(per_page, 100),
            "order": "desc"
        }
        result = self._make_request("/search/repositories", params)
        return result.get("items", []) if result else []
    
    def get_repository(self, owner: str, repo: str) -> Optional[Dict]:
        """
        Get detailed repository information.
        
        Args:
            owner: Repository owner
            repo: Repository name
            
        Returns:
            Repository object
        """
        return self._make_request(f"/repos/{owner}/{repo}")
    
    def get_repository_languages(self, owner: str, repo: str) -> Optional[Dict]:
        """
        Get programming languages used in repository.
        
        Args:
            owner: Repository owner
            repo: Repository name
            
        Returns:
            Dictionary of languages and byte counts
        """
        return self._make_request(f"/repos/{owner}/{repo}/languages")
    
    def get_contributors(self, owner: str, repo: str, per_page: int = 1) -> Optional[List[Dict]]:
        """
        Get repository contributors.
        
        Args:
            owner: Repository owner
            repo: Repository name
            per_page: Results per page
            
        Returns:
            List of contributor objects
        """
        params = {"per_page": min(per_page, 100), "anon": "true"}
        return self._make_request(f"/repos/{owner}/{repo}/contributors", params)
    
    def get_releases(self, owner: str, repo: str, per_page: int = 100) -> Optional[List[Dict]]:
        """
        Get repository releases.
        
        Args:
            owner: Repository owner
            repo: Repository name
            per_page: Results per page
            
        Returns:
            List of release objects
        """
        params = {"per_page": min(per_page, 100)}
        return self._make_request(f"/repos/{owner}/{repo}/releases", params)
    
    def get_commits(self, owner: str, repo: str, per_page: int = 30) -> Optional[List[Dict]]:
        """
        Get recent commits.
        
        Args:
            owner: Repository owner
            repo: Repository name
            per_page: Results per page
            
        Returns:
            List of commit objects
        """
        params = {"per_page": min(per_page, 100)}
        return self._make_request(f"/repos/{owner}/{repo}/commits", params)
    
    
    def extract_primary_language(self, languages: Optional[Dict]) -> str:
        """
        Extract primary language from languages dict.
        
        Args:
            languages: Language dictionary from API
            
        Returns:
            Primary language name or "Unknown"
        """
        if not languages:
            return "Unknown"
        
        if isinstance(languages, dict):
            sorted_langs = sorted(languages.items(), key=lambda x: x[1], reverse=True)
            return sorted_langs[0][0] if sorted_langs else "Unknown"
        
        return "Unknown"
    
    def should_throttle(self) -> bool:
        """
        Check if API should be throttled (approaching rate limit).
        
        Returns:
            True if remaining < 10%
        """
        if self.rate_limit_remaining < 50:
            return True
        return False
    
    def get_rate_limit_status(self) -> Dict:
        """
        Get current rate limit status.
        
        Returns:
            Dictionary with rate limit info
        """
        return {
            "remaining": self.rate_limit_remaining,
            "reset": self.rate_limit_reset,
            "requests_made": self.requests_made,
            "authenticated": bool(self.token)
        }
    
    def _get_reset_time(self) -> datetime:
        """Get rate limit reset time."""
        if self.rate_limit_reset:
            return datetime.utcfromtimestamp(self.rate_limit_reset)
        return datetime.utcnow() + timedelta(hours=1)
