"""
__init__.py - GitHub Security Intelligence Data Collector Package
"""

__version__ = "2.0.0"
__author__ = "GitHub Security Intelligence Team"
__description__ = "Advanced collection of structured metadata about cybersecurity repositories from GitHub"

from .github_client import GitHubClient
from .graphql_client import GraphQLClient
from .classifier import RepositoryClassifier
from .collector import SecurityRepositoryCollector
from .interactive import InteractiveCollector

__all__ = [
    "GitHubClient",
    "GraphQLClient",
    "RepositoryClassifier",
    "SecurityRepositoryCollector",
    "InteractiveCollector"
]

