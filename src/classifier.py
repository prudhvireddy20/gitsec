"""
Repository classification and advanced intelligence analysis.
Includes star velocity, activity scoring, trend detection, and advisory signals.
"""
from typing import Dict, Tuple, List
from datetime import datetime, timedelta


class RepositoryClassifier:
    """Classify repositories by category, risk, and trend signals."""
    
    # Keywords for classification
    OFFENSIVE_INDICATORS = {"exploit", "bypass", "rce", "payload", "shellcode", "weaponized", "attack"}
    POC_INDICATORS = {"proof of concept", "poc", "rce", "exploit", "bypass", "demonstration"}
    DEFENSIVE_INDICATORS = {"detection", "defense", "security", "monitoring", "edr", "ids", "firewall", "waf", "endpoint"}
    INTEL_INDICATORS = {"threat", "intelligence", "ioc", "malware", "forensics", "analysis", "adversary"}
    FRAMEWORK_INDICATORS = {"framework", "platform", "engine", "orchestration", "management"}
    
    RISK_KEYWORDS = {"exploit", "rce", "bypass", "zero day", "0day", "payload", "shellcode", "poc", "proof of concept"}
    TREND_KEYWORDS = {"llm", "ai security", "ai-security", "supply chain", "container escape", "edr bypass", "zero day"}
    
    @staticmethod
    def classify_repository(repo_data: Dict) -> Tuple[str, bool]:
        """
        Classify repository into category with risk assessment.
        
        Args:
            repo_data: Repository metadata
            
        Returns:
            Tuple of (category, risk_flag)
        """
        name = repo_data.get("name", "").lower()
        description = repo_data.get("description", "").lower() if repo_data.get("description") else ""
        topics = [t.lower() for t in repo_data.get("topics", [])] if repo_data.get("topics") else []
        
        # Combine all text for analysis
        all_text = f"{name} {description} {' '.join(topics)}"
        
        risk_flag = False
        
        # Check for high-risk indicators
        for keyword in RepositoryClassifier.RISK_KEYWORDS:
            if keyword in description or keyword in name:
                risk_flag = True
                break
        
        # Classify by category (priority order)
        if any(keyword in all_text for keyword in RepositoryClassifier.POC_INDICATORS):
            return "Research_PoC", risk_flag or "exploit" in all_text
        
        if any(keyword in all_text for keyword in RepositoryClassifier.DEFENSIVE_INDICATORS):
            return "Defensive_Tool", False
        
        if any(keyword in all_text for keyword in RepositoryClassifier.INTEL_INDICATORS):
            return "Threat_Intelligence_Tool", False
        
        if any(keyword in all_text for keyword in RepositoryClassifier.FRAMEWORK_INDICATORS):
            return "Security_Framework", False
        
        if any(keyword in all_text for keyword in RepositoryClassifier.OFFENSIVE_INDICATORS):
            return "Offensive_Research", risk_flag
        
        return "Unknown", False
    
    @staticmethod
    def is_trending(repo_data: Dict, created_days_ago: int) -> bool:
        """
        Determine if repository is trending using multiple signals.
        
        Args:
            repo_data: Repository metadata
            created_days_ago: Days since repository creation
            
        Returns:
            True if repository shows trending signals
        """
        stars = repo_data.get("stargazers_count", 0)
        description = repo_data.get("description", "").lower() if repo_data.get("description") else ""
        topics = [t.lower() for t in repo_data.get("topics", [])] if repo_data.get("topics") else []
        
        # Trend signal 1: New repo with good stars
        if created_days_ago <= 30 and stars >= 100:
            return True
        
        # Trend signal 2: High weekly star growth
        weekly_growth = repo_data.get("weekly_star_growth", 0)
        if weekly_growth > 15:
            return True
        
        # Trend signal 3: Contains trending keywords
        for keyword in RepositoryClassifier.TREND_KEYWORDS:
            if keyword in description or keyword in ' '.join(topics):
                return True
        
        # Trend signal 4: High fork growth rate
        fork_to_star_ratio = repo_data.get("fork_to_star_ratio", 0)
        if fork_to_star_ratio > 0.4:
            return True
        
        return False
    
    @staticmethod
    def calculate_activity_score(repo_data: Dict) -> str:
        """
        Calculate activity score based on comprehensive signals.
        
        Args:
            repo_data: Repository metadata
            
        Returns:
            Activity score: "High", "Medium", or "Low"
        """
        days_since_update = repo_data.get("days_since_last_commit", float('inf'))
        contributor_count = repo_data.get("contributor_count", 0)
        release_count = repo_data.get("release_count", 0)
        stars = repo_data.get("stargazers_count", 0)
        weekly_commits = repo_data.get("weekly_commit_count", 0)
        
        score = 0
        
        # Recent activity (weight: 35%)
        if days_since_update <= 3:
            score += 35
        elif days_since_update <= 7:
            score += 30
        elif days_since_update <= 14:
            score += 20
        elif days_since_update <= 30:
            score += 10
        
        # Contributor count (weight: 30%)
        if contributor_count >= 100:
            score += 30
        elif contributor_count >= 50:
            score += 25
        elif contributor_count >= 20:
            score += 20
        elif contributor_count >= 10:
            score += 15
        elif contributor_count >= 3:
            score += 8
        
        # Release frequency (weight: 20%)
        if release_count >= 20:
            score += 20
        elif release_count >= 10:
            score += 15
        elif release_count >= 5:
            score += 12
        elif release_count >= 2:
            score += 8
        
        # Star momentum (weight: 15%)
        if stars >= 5000:
            score += 15
        elif stars >= 1000:
            score += 12
        elif stars >= 500:
            score += 8
        elif stars >= 100:
            score += 5
        
        if score >= 70:
            return "High"
        elif score >= 35:
            return "Medium"
        else:
            return "Low"
    
    @staticmethod
    def calculate_star_velocity(
        current_stars: int,
        stars_one_week_ago: int,
        stars_one_month_ago: int,
        days_since_creation: int
    ) -> Dict[str, float]:
        """
        Calculate star velocity metrics.
        
        Args:
            current_stars: Current star count
            stars_one_week_ago: Star count 7 days ago (estimated)
            stars_one_month_ago: Star count 30 days ago (estimated)
            days_since_creation: Days since repo creation
            
        Returns:
            Dictionary with velocity metrics
        """
        # Weekly growth percentage
        weekly_growth = 0
        if stars_one_week_ago > 0:
            weekly_growth = ((current_stars - stars_one_week_ago) / stars_one_week_ago) * 100
        
        # Monthly growth percentage
        monthly_growth = 0
        if stars_one_month_ago > 0:
            monthly_growth = ((current_stars - stars_one_month_ago) / stars_one_month_ago) * 100
        
        # Daily average
        daily_average = max(1, current_stars / max(days_since_creation, 1))
        
        return {
            "weekly_growth_percent": round(weekly_growth, 2),
            "monthly_growth_percent": round(monthly_growth, 2),
            "daily_average_stars": round(daily_average, 2),
            "velocity_category": RepositoryClassifier._velocity_category(weekly_growth)
        }
    
    @staticmethod
    def _velocity_category(weekly_growth: float) -> str:
        """Categorize star velocity."""
        if weekly_growth > 50:
            return "Rapid"
        elif weekly_growth > 20:
            return "Fast"
        elif weekly_growth > 5:
            return "Moderate"
        else:
            return "Stable"
    
    @staticmethod
    def estimate_weekly_growth(repo_data: Dict) -> str:
        """
        Estimate weekly growth (display format).
        
        Args:
            repo_data: Repository metadata
            
        Returns:
            Growth estimate string
        """
        days_since_creation = repo_data.get("days_since_creation", 1)
        stars = repo_data.get("stargazers_count", 0)
        days_since_update = repo_data.get("days_since_last_commit", 999)
        
        if days_since_creation < 7:
            return "N/A (New repo)"
        
        velocity = repo_data.get("velocity_category", "Unknown")
        weekly_growth = repo_data.get("weekly_star_growth", 0)
        
        indicator = "📈" if weekly_growth > 0 else "→"
        
        # Adjust if stale
        if days_since_update > 90:
            return f"{weekly_growth:.1f}% {indicator} (stale)"
        elif days_since_update > 30:
            return f"{weekly_growth:.1f}% {indicator} ⚠️"
        
        return f"{weekly_growth:.1f}% {indicator}"
    
    @staticmethod
    def assess_advisory_severity(advisories: List[Dict]) -> Tuple[int, str]:
        """
        Assess severity of security advisories.
        
        Args:
            advisories: List of advisory objects
            
        Returns:
            Tuple of (advisory_count, max_severity)
        """
        if not advisories:
            return 0, "None"
        
        severity_levels = {"critical": 4, "high": 3, "medium": 2, "low": 1, "unknown": 0}
        max_severity_level = 0
        max_severity_name = "unknown"
        
        for advisory in advisories:
            severity = advisory.get("severity", "unknown").lower()
            level = severity_levels.get(severity, 0)
            if level > max_severity_level:
                max_severity_level = level
                max_severity_name = severity
        
        return len(advisories), max_severity_name
    
    @staticmethod
    def calculate_fork_to_star_ratio(forks: int, stars: int) -> float:
        """
        Calculate fork to star ratio (indicates maintenance).
        
        Args:
            forks: Fork count
            stars: Star count
            
        Returns:
            Ratio of forks to stars
        """
        if stars == 0:
            return 0
        return round(forks / stars, 3)
