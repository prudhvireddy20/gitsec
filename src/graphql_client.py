"""
GraphQL API Client for batch repository data collection.
Reduces API calls from ~3-4 per repo to 1 batch query for multiple repos.
"""
import os
from typing import Dict, List, Optional, Any
import requests
from datetime import datetime, timedelta


class GraphQLClient:
    """GraphQL API client for batch data retrieval."""
    
    def __init__(self, token: Optional[str] = None):
        """
        Initialize GraphQL client.
        
        Args:
            token: GitHub personal access token (required for GraphQL)
        """
        self.token = token or os.getenv("GITHUB_TOKEN")
        self.endpoint = "https://api.github.com/graphql"
        self.rate_limit_remaining = 5000
        self.rate_limit_reset = None
        self.headers = {
            "Authorization": f"Bearer {self.token}" if self.token else "",
            "Content-Type": "application/json",
            "User-Agent": "GitSecAgent/2.0"
        }
    
    def execute(self, query: str, variables: Optional[Dict] = None) -> Optional[Dict]:
        """
        Execute GraphQL query.
        
        Args:
            query: GraphQL query string
            variables: Query variables
            
        Returns:
            Response data or None if error
        """
        if not self.token:
            return None
        
        try:
            payload = {
                "query": query,
                "variables": variables or {}
            }
            
            response = requests.post(
                self.endpoint,
                json=payload,
                headers=self.headers,
                timeout=15
            )
            
            # Extract rate limit information
            data = response.json()
            if "rateLimit" in data:
                rate_info = data["rateLimit"]
                self.rate_limit_remaining = rate_info.get("remaining", 5000)
                reset_at = rate_info.get("resetAt")
                if reset_at:
                    self.rate_limit_reset = datetime.fromisoformat(reset_at.replace('Z', '+00:00'))
            
            if response.status_code != 200:
                if "errors" in data:
                    errors = data.get("errors", [])
                    if errors:
                        print(f"GraphQL Error: {errors[0].get('message', 'Unknown error')}")
                return None
            
            return data.get("data")
        
        except Exception as e:
            print(f"GraphQL Request Error: {e}")
            return None
    
    def batch_fetch_repositories(self, repos: List[Dict], batch_size: int = 10) -> List[Dict]:
        """
        Batch fetch repository data using GraphQL.
        
        Args:
            repos: List of repository objects with 'name' and 'owner' keys
            batch_size: Number of repos per GraphQL query
            
        Returns:
            List of enriched repository data
        """
        enriched = []
        
        for i in range(0, len(repos), batch_size):
            batch = repos[i:i+batch_size]
            
            # Build GraphQL query aliases for batch
            aliases = []
            for j, repo in enumerate(batch):
                owner = repo.get("owner", {}).get("login") or repo.get("owner")
                name = repo.get("name")
                
                aliases.append(f"""
                repo{j}: repository(owner: "{owner}", name: "{name}") {{
                    languages(first: 10) {{
                        nodes {{
                            name
                        }}
                    }}
                    mentionableUsers(first: 1) {{
                        totalCount
                    }}
                    refs(refPrefix: "refs/heads/", first: 1, orderBy: {{field: TAG_COMMIT_DATE, direction: DESC}}) {{
                        edges {{
                            node {{
                                name
                            }}
                        }}
                    }}
                    releases(first: 100, orderBy: {{field: CREATED_AT, direction: DESC}}) {{
                        totalCount
                        nodes {{
                            publishedAt
                        }}
                    }}
                    defaultBranchRef {{
                        target {{
                            ... on Commit {{
                                history(first: 1) {{
                                    totalCount
                                    nodes {{
                                        committedDate
                                    }}
                                }}
                            }}
                        }}
                    }}
                }}
                """)
            
            query = f"""
            query {{
                {' '.join(aliases)}
                rateLimit {{
                    remaining
                    resetAt
                }}
            }}
            """
            
            result = self.execute(query)
            
            if result:
                for j, repo in enumerate(batch):
                    repo_data = result.get(f"repo{j}")
                    if repo_data:
                        enriched.append({
                            **repo,
                            "_graphql_data": repo_data
                        })
                    else:
                        enriched.append(repo)
        
        return enriched
    
    def fetch_star_timeline(self, owner: str, repo: str, days: int = 7) -> Optional[int]:
        """
        Estimate daily star growth (GraphQL approximation).
        Note: Exact stargazer timeline requires pagination.
        
        Args:
            owner: Repository owner
            repo: Repository name
            days: Number of days to look back
            
        Returns:
            Estimated daily star growth or None
        """
        if not self.token:
            return None
        
        query = """
        query ($owner: String!, $repo: String!) {
            repository(owner: $owner, name: $repo) {
                stargazers(first: 1) {
                    totalCount
                }
            }
            rateLimit {
                remaining
                resetAt
            }
        }
        """
        
        result = self.execute(query, {"owner": owner, "repo": repo})
        
        if result and "repository" in result:
            total_stars = result["repository"]["stargazers"]["totalCount"]
            # Very rough estimation
            return max(1, total_stars // max(days, 1))
        
        return None
    
    def fetch_security_advisories(self, owner: str, repo: str) -> List[Dict]:
        """
        Fetch security advisories linked to repository.
        Note: Requires specific query permissions.
        
        Args:
            owner: Repository owner
            repo: Repository name
            
        Returns:
            List of advisory information
        """
        if not self.token:
            return []
        
        query = """
        query ($owner: String!, $repo: String!) {
            repository(owner: $owner, name: $repo) {
                vulnerabilityAlerts(first: 10) {
                    nodes {
                        number
                        severity
                        vulnerableManifestPath
                        manifestPath
                        vulnerableRequirements
                        securityVulnerability {
                            package {
                                name
                            }
                            advisory {
                                description
                                cvss {
                                    score
                                }
                            }
                        }
                    }
                }
            }
            rateLimit {
                remaining
                resetAt
            }
        }
        """
        
        result = self.execute(query, {"owner": owner, "repo": repo})
        
        if result and "repository" in result:
            alerts = result["repository"].get("vulnerabilityAlerts", {})
            return alerts.get("nodes", [])
        
        return []
    
    def should_throttle(self) -> bool:
        """
        Check if API should be throttled.
        
        Returns:
            True if approaching rate limit
        """
        # Throttle when below 10% of limit
        return self.rate_limit_remaining < 500
    
    def get_reset_time(self) -> Optional[datetime]:
        """Get rate limit reset time."""
        return self.rate_limit_reset
