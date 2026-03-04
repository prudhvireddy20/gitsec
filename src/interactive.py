"""
Interactive user input module for dynamic collection parameters.
Allows users to customize topics, keywords, and time-based filtering.
"""
from typing import List, Tuple, Dict
from datetime import datetime, timedelta


class InteractiveCollector:
    """Handle user input and interactive collection parameters."""
    
    TIME_FRAMES = {
        "1": ("1 day", 1),
        "7": ("7 days", 7),
        "30": ("1 month", 30)
    }
    
    @staticmethod
    def get_user_topics() -> List[str]:
        """
        Get custom security topics from user input.
        
        Returns:
            List of custom topics or default topics if user chooses
        """
        print("\n" + "=" * 60)
        print("CUSTOM TOPICS INPUT")
        print("=" * 60)
        print("\nDefault security topics:")
        defaults = [
            "cybersecurity",
            "red-team",
            "blue-team",
            "threat-intelligence",
            "cloud-security",
            "ai-security",
            "vulnerability-scanner",
            "malware-analysis"
        ]
        for i, topic in enumerate(defaults, 1):
            print(f"  {i}. {topic}")
        
        choice = input("\nUse default topics? (y/n): ").strip().lower()
        
        if choice == 'y':
            return [f"topic:{t}" for t in defaults]
        
        print("\nEnter custom topics (comma-separated, e.g., 'cloud-security, kubernetes, container'):")
        user_input = input(">>> ").strip()
        
        if not user_input:
            print("No input provided, using defaults.")
            return [f"topic:{t}" for t in defaults]
        
        custom_topics = [f"topic:{t.strip()}" for t in user_input.split(",")]
        print(f"✓ Added {len(custom_topics)} custom topics")
        return custom_topics
    
    @staticmethod
    def get_user_keywords() -> List[str]:
        """
        Get custom security keywords from user input.
        
        Returns:
            List of custom keywords or default keywords if user chooses
        """
        print("\n" + "=" * 60)
        print("CUSTOM KEYWORDS INPUT")
        print("=" * 60)
        print("\nDefault security keywords:")
        defaults = [
            "EDR bypass",
            "container escape",
            "zero day",
            "LLM security",
            "supply chain attack",
            "detection engineering",
            "security research",
            "vulnerability discovery"
        ]
        for i, keyword in enumerate(defaults, 1):
            print(f"  {i}. {keyword}")
        
        choice = input("\nUse default keywords? (y/n): ").strip().lower()
        
        if choice == 'y':
            return defaults
        
        print("\nEnter custom keywords (comma-separated):")
        print("Examples: 'LLM jailbreak, prompt injection, adversarial attacks'")
        user_input = input(">>> ").strip()
        
        if not user_input:
            print("No input provided, using defaults.")
            return defaults
        
        custom_keywords = [k.strip() for k in user_input.split(",")]
        print(f"✓ Added {len(custom_keywords)} custom keywords")
        return custom_keywords
    
    @staticmethod
    def get_user_timeframe() -> Tuple[int, str]:
        """
        Get time-based filtering preference from user.
        
        Returns:
            Tuple of (days_to_search, timeframe_label)
        """
        print("\n" + "=" * 60)
        print("TIME-BASED FILTERING")
        print("=" * 60)
        print("\nSelect data collection timeframe:")
        print("  1. Last 1 day")
        print("  7. Last 7 days")
        print("  30. Last 1 month")
        
        choice = input("\nEnter choice (1/7/30): ").strip()
        
        if choice in InteractiveCollector.TIME_FRAMES:
            label, days = InteractiveCollector.TIME_FRAMES[choice]
            print(f"✓ Selected: {label}")
            return days, label
        
        print("Invalid choice, defaulting to 7 days")
        return 7, "7 days"
    
    @staticmethod
    def get_collection_mode() -> str:
        """
        Get collection mode preference from user.
        
        Returns:
            Collection mode: 'interactive', 'default', or 'hybrid'
        """
        print("\n" + "=" * 60)
        print("COLLECTION MODE")
        print("=" * 60)
        print("\nSelect collection mode:")
        print("  1. Default (pre-configured topics & keywords)")
        print("  2. Custom (your own topics & keywords)")
        print("  3. Hybrid (combine default + custom)")
        
        choice = input("\nEnter choice (1/2/3): ").strip()
        
        modes = {
            "1": "default",
            "2": "custom",
            "3": "hybrid"
        }
        
        mode = modes.get(choice, "default")
        print(f"✓ Selected: {mode} mode")
        return mode
    
    @staticmethod
    def build_search_query(keyword: str, timeframe: int) -> str:
        """
        Build GitHub search query with time-based filtering.
        
        Args:
            keyword: Search keyword
            timeframe: Days to look back
            
        Returns:
            Complete search query string
        """
        date_threshold = (datetime.now() - timedelta(days=timeframe)).strftime("%Y-%m-%d")
        return f'"{keyword}" stars:>10 created:>{date_threshold}'
    
    @staticmethod
    def build_topic_query(topic: str, timeframe: int) -> str:
        """
        Build GitHub topic search query with time-based filtering.
        
        Args:
            topic: Search topic
            timeframe: Days to look back
            
        Returns:
            Complete search query string
        """
        date_threshold = (datetime.now() - timedelta(days=timeframe)).strftime("%Y-%m-%d")
        return f'{topic} stars:>10 created:>{date_threshold}'
    
    @staticmethod
    def display_summary(topics: List[str], keywords: List[str], timeframe_label: str) -> None:
        """
        Display collection summary to user.
        
        Args:
            topics: List of topics
            keywords: List of keywords
            timeframe_label: Time frame label
        """
        print("\n" + "=" * 60)
        print("COLLECTION SUMMARY")
        print("=" * 60)
        print(f"\nTimeframe: {timeframe_label}")
        print(f"Topics: {len(topics)}")
        for topic in topics[:5]:
            print(f"  • {topic}")
        if len(topics) > 5:
            print(f"  ... and {len(topics) - 5} more")
        
        print(f"\nKeywords: {len(keywords)}")
        for keyword in keywords[:5]:
            print(f"  • {keyword}")
        if len(keywords) > 5:
            print(f"  ... and {len(keywords) - 5} more")
        
        print(f"\nTotal searches: {len(topics) + len(keywords)}")
        print("\n" + "=" * 60)
        print("Starting collection...")
        print("=" * 60 + "\n")
