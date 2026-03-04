"""
Main data collection logic for GitHub security repositories.
Supports custom topics, keywords, and time-based filtering.
"""
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import json
from src.github_client import GitHubClient
from src.classifier import RepositoryClassifier


class SecurityRepositoryCollector:
    """Collects and processes security-related GitHub repositories with dynamic parameters."""
    
    # Default Topic-based searches
    DEFAULT_SECURITY_TOPICS = [
        "topic:cybersecurity",
        "topic:red-team",
        "topic:blue-team",
        "topic:threat-intelligence",
        "topic:cloud-security",
        "topic:ai-security",
        "topic:vulnerability-scanner",
        "topic:malware-analysis"
    ]
    
    # Default Keyword-based searches
    DEFAULT_SECURITY_KEYWORDS = [
        "EDR bypass",
        "container escape",
        "zero day",
        "LLM security",
        "supply chain attack",
        "detection engineering",
        "security research",
        "vulnerability discovery"
    ]
    
    def __init__(
        self,
        token: Optional[str] = None,
        topics: Optional[List[str]] = None,
        keywords: Optional[List[str]] = None,
        timeframe_days: int = 7
    ):
        """
        Initialize collector with optional custom parameters.
        
        Args:
            token: GitHub personal access token
            topics: Custom topics (overrides defaults if provided)
            keywords: Custom keywords (overrides defaults if provided)
            timeframe_days: Days to look back for repositories (1, 7, or 30)
        """
        self.client = GitHubClient(token)
        self.repositories = []
        
        # Use custom or default topics/keywords
        self.topics = topics if topics else self.DEFAULT_SECURITY_TOPICS
        self.keywords = keywords if keywords else self.DEFAULT_SECURITY_KEYWORDS
        
        # Validate timeframe
        if timeframe_days not in [1, 7, 30]:
            print(f"⚠ Invalid timeframe {timeframe_days}, defaulting to 7 days")
            timeframe_days = 7
        
        self.timeframe_days = timeframe_days
        self.search_date_threshold = (datetime.now() - timedelta(days=timeframe_days)).strftime("%Y-%m-%d")
    
    def collect_from_topics(self) -> List[Dict]:
        """
        Collect repositories by topics with time-based filtering.
        
        Returns:
            List of repository metadata dictionaries
        """
        collected = []
        
        for topic_query in self.topics:
            # Build query with time-based filtering
            search_query = f'{topic_query} stars:>10 created:>{self.search_date_threshold}'
            print(f"Searching: {topic_query} (last {self.timeframe_days} days)")
            repos = self.client.search_repositories(search_query, per_page=100)
            
            if not repos:
                print(f"  → No results")
                continue
            
            print(f"  → Found {len(repos)} repositories")
            
            for repo in repos:
                processed = self._process_repository(repo)
                if processed and processed not in collected:
                    collected.append(processed)
        
        return collected
    
    def collect_from_keywords(self) -> List[Dict]:
        """
        Collect repositories by keywords with time-based filtering.
        
        Returns:
            List of repository metadata dictionaries
        """
        collected = []
        
        for keyword in self.keywords:
            # Build query with time-based filtering
            search_query = f'"{keyword}" stars:>10 created:>{self.search_date_threshold}'
            print(f"Searching: {keyword} (last {self.timeframe_days} days)")
            repos = self.client.search_repositories(search_query, per_page=100)
            
            if not repos:
                print(f"  → No results")
                continue
            
            print(f"  → Found {len(repos)} repositories")
            
            for repo in repos:
                # Skip duplicates
                if not any(r["repository_name"] == repo["name"] and r["owner_name"] == repo["owner"]["login"] for r in collected):
                    processed = self._process_repository(repo)
                    if processed:
                        collected.append(processed)
        
        return collected
    
    def _process_repository(self, repo_data: Dict) -> Optional[Dict]:
        """
        Process a single repository with intelligent rate limiting.
        
        Args:
            repo_data: Raw repository data from GitHub API
            
        Returns:
            Processed repository metadata or None if invalid
        """
        # Validation: ignore repos with no description
        if not repo_data.get("description"):
            return None
        
        # Validation: ignore low-star repos (unless newly created)
        stars = repo_data.get("stargazers_count", 0)
        created_at = repo_data.get("created_at", "")
        days_since_creation = self._days_since(created_at) if created_at else 999
        
        if stars < 10 and days_since_creation > 30:
            return None
        
        owner = repo_data.get("owner", {})
        
        # Calculate metrics
        updated_at = repo_data.get("updated_at", "")
        days_since_update = self._days_since(updated_at) if updated_at else 999
        
        # Smart rate limiting: reduce API calls if approaching limit
        should_fetch_extended = not self.client.should_throttle()
        
        forks = repo_data.get("forks_count", 0)
        primary_language = "Unknown"
        contributor_count = 0
        release_count = 0
        
        if should_fetch_extended:
            # Get additional data only if not throttling
            languages = self.client.get_repository_languages(owner.get("login"), repo_data.get("name"))
            primary_language = self.client.extract_primary_language(languages)
            
            # Get contributors
            contributors = self.client.get_contributors(owner.get("login"), repo_data.get("name"), per_page=1)
            contributor_count = len(contributors) if contributors else 0
            
            # Get releases
            releases = self.client.get_releases(owner.get("login"), repo_data.get("name"))
            release_count = len(releases) if releases else 0
        
        # Calculate star velocity metrics
        weekly_star_growth = max(0, (stars / max(days_since_creation, 7)) * 7) if days_since_creation > 0 else 0
        fork_to_star_ratio = RepositoryClassifier.calculate_fork_to_star_ratio(forks, stars)
        
        # Build enriched data with new intelligence signals
        enriched_repo = {
            **repo_data,
            "days_since_last_commit": days_since_update,
            "days_since_creation": days_since_creation,
            "contributor_count": contributor_count,
            "release_count": release_count,
            "primary_language": primary_language,
            "weekly_star_growth": round(weekly_star_growth, 2),
            "fork_to_star_ratio": fork_to_star_ratio,
            "weekly_commit_count": 0  # Placeholder, would need commit API
        }
        
        # Classify
        category, risk_flag = RepositoryClassifier.classify_repository(enriched_repo)
        trend_flag = RepositoryClassifier.is_trending(enriched_repo, days_since_creation)
        activity_score = RepositoryClassifier.calculate_activity_score(enriched_repo)
        weekly_growth = RepositoryClassifier.estimate_weekly_growth(enriched_repo)
        
        return {
            "repository_name": repo_data.get("name"),
            "owner_name": owner.get("login"),
            "owner_type": owner.get("type", "Unknown"),
            "description": repo_data.get("description"),
            "primary_language": primary_language,
            "created_date": created_at.split('T')[0] if created_at else None,
            "last_updated_date": updated_at.split('T')[0] if updated_at else None,
            "stars": stars,
            "forks_count": forks,
            "open_issues_count": repo_data.get("open_issues_count", 0),
            "watchers_count": repo_data.get("watchers_count", 0),
            "topics": repo_data.get("topics", []),
            "license_type": repo_data.get("license", {}).get("name") if repo_data.get("license") else None,
            "days_since_last_commit": days_since_update,
            "number_of_releases": release_count,
            "contributor_count": contributor_count,
            "category": category,
            "risk_flag": risk_flag,
            "trend_flag": trend_flag,
            "activity_score": activity_score,
            "weekly_star_growth": weekly_star_growth,
            "fork_to_star_ratio": fork_to_star_ratio,
            "weekly_growth_estimate": weekly_growth,
            "repository_url": repo_data.get("html_url")
        }
    
    @staticmethod
    def _days_since(iso_date_string: str) -> int:
        """
        Calculate days since a date.
        
        Args:
            iso_date_string: ISO format date string
            
        Returns:
            Number of days since date
        """
        try:
            date = datetime.fromisoformat(iso_date_string.replace('Z', '+00:00'))
            delta = datetime.now(date.tzinfo) - date
            return delta.days
        except:
            return 999
    
    def collect_all(self) -> List[Dict]:
        """
        Perform all collection methods with custom parameters.
        
        Returns:
            Combined list of repositories
        """
        print("Starting GitHub Security Intelligence Data Collection...\n")
        
        # Display collection parameters
        rate_status = self.client.get_rate_limit_status()
        auth_status = "✓ Authenticated" if rate_status.get("authenticated") else "⚠ Anonymous (unauthenticated)"
        
        print("=" * 60)
        print("COLLECTION PARAMETERS")
        print("=" * 60)
        print(f"Authentication: {auth_status}")
        print(f"Rate Limit: {rate_status.get('remaining')}/5000")
        print(f"Timeframe: Last {self.timeframe_days} days (since {self.search_date_threshold})")
        print(f"Topics: {len(self.topics)}")
        print(f"Keywords: {len(self.keywords)}")
        print(f"Total Searches: {len(self.topics) + len(self.keywords)}")
        print("=" * 60 + "\n")
        
        all_repos = []
        
        print("=== Collecting by Topics ===")
        topic_repos = self.collect_from_topics()
        all_repos.extend(topic_repos)
        print(f"✓ Found {len(topic_repos)} repositories from topic search\n")
        
        rate_status = self.client.get_rate_limit_status()
        print(f"Rate Limit Remaining: {rate_status.get('remaining')}/5000\n")
        
        print("=== Collecting by Keywords ===")
        keyword_repos = self.collect_from_keywords()
        all_repos.extend(keyword_repos)
        print(f"✓ Found {len(keyword_repos)} repositories from keyword search\n")
        
        # Deduplicate
        unique_repos = []
        seen = set()
        for repo in all_repos:
            key = (repo["repository_name"], repo["owner_name"])
            if key not in seen:
                seen.add(key)
                unique_repos.append(repo)
        
        self.repositories = unique_repos
        return unique_repos
    
    def export_json(self, filepath: str, pretty: bool = True) -> None:
        """
        Export repositories to JSON file.
        
        Args:
            filepath: Output file path
            pretty: Whether to pretty-print JSON
        """
        output = {
            "source": "github",
            "collection_date": datetime.now().strftime("%Y-%m-%d"),
            "collection_time": datetime.now().isoformat(),
            "total_repositories": len(self.repositories),
            "repositories": self.repositories
        }
        
        with open(filepath, 'w') as f:
            json.dump(output, f, indent=2 if pretty else None)
        
        print(f"Exported {len(self.repositories)} repositories to {filepath}")
    
    def get_summary_stats(self) -> Dict:
        """
        Calculate summary statistics.
        
        Returns:
            Dictionary of statistics
        """
        if not self.repositories:
            return {}
        
        categories = {}
        risk_count = 0
        trend_count = 0
        total_stars = 0
        languages = {}
        
        for repo in self.repositories:
            # Category stats
            category = repo.get("category", "Unknown")
            categories[category] = categories.get(category, 0) + 1
            
            # Risk and trend
            if repo.get("risk_flag"):
                risk_count += 1
            if repo.get("trend_flag"):
                trend_count += 1
            
            # Stars
            total_stars += repo.get("stars", 0)
            
            # Languages
            lang = repo.get("primary_language", "Unknown")
            languages[lang] = languages.get(lang, 0) + 1
        
        return {
            "total_repositories": len(self.repositories),
            "categories": categories,
            "high_risk_count": risk_count,
            "trending_count": trend_count,
            "average_stars": total_stars // len(self.repositories) if self.repositories else 0,
            "primary_languages": languages
        }
