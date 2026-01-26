"""
Configuration for Product Hunt Scraper

Customize scraping behavior by modifying these settings.
"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ScraperConfig:
    """Configuration options for the scraper."""

    # Request settings
    timeout: int = 30
    max_retries: int = 3
    retry_delay: float = 2.0  # Base delay for exponential backoff

    # Rate limiting
    request_delay: float = 1.0  # Delay between requests in seconds

    # User agent
    user_agent: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

    # Output settings
    include_empty_fields: bool = True
    max_makers: int = 10  # Maximum number of makers to include

    # Proxy settings (optional)
    proxy: Optional[str] = None  # e.g., "http://user:pass@proxy:8080"

    # Headers
    custom_headers: dict = field(default_factory=dict)

    def get_headers(self) -> dict:
        """Get complete headers for requests."""
        headers = {
            "User-Agent": self.user_agent,
            "Accept": "application/json",
            "Accept-Language": "en-US,en;q=0.9",
            "Content-Type": "application/json",
            "Origin": "https://www.producthunt.com",
            "Referer": "https://www.producthunt.com/",
        }
        headers.update(self.custom_headers)
        return headers


# Default configuration instance
default_config = ScraperConfig()


# Scraping modes
class ScrapeMode:
    PRODUCT = "product"  # Single product URL
    LEADERBOARD = "leaderboard"  # Daily/weekly/monthly leaderboard
    SEARCH = "search"  # Search results
    HOMEPAGE = "homepage"  # Homepage products
    BATCH = "batch"  # Multiple URLs from file


# Output formats
class OutputFormat:
    JSON = "json"
    JSONL = "jsonl"
    CSV = "csv"


# Leaderboard periods
class LeaderboardPeriod:
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
