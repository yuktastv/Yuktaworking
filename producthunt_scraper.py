"""
Product Hunt Scraper

Scrapes product information from Product Hunt including:
- Product details (name, tagline, description, URLs)
- Engagement metrics (votes, comments, followers, rank)
- Topics/categories
- Maker information (name, username, social links, emails)
"""

import json
import re
import time
from dataclasses import dataclass, field
from typing import Optional
from urllib.parse import urljoin

import httpx
from bs4 import BeautifulSoup


# GraphQL endpoint
GRAPHQL_URL = "https://www.producthunt.com/frontend/graphql"

# Default headers to mimic browser
DEFAULT_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json",
    "Accept-Language": "en-US,en;q=0.9",
    "Content-Type": "application/json",
    "Origin": "https://www.producthunt.com",
    "Referer": "https://www.producthunt.com/",
}


@dataclass
class MakerInfo:
    """Represents a product maker's information."""
    name: Optional[str] = None
    username: Optional[str] = None
    headline: Optional[str] = None
    twitter_url: Optional[str] = None
    profile_url: Optional[str] = None
    email: Optional[str] = None
    email_status: Optional[str] = None


@dataclass
class ProductData:
    """Represents scraped product data."""
    type: str = "Product"
    product_url: Optional[str] = None
    product_name: Optional[str] = None
    product_tagline: Optional[str] = None
    product_thumbnail_url: Optional[str] = None
    website_url: Optional[str] = None
    votes_count: int = 0
    comments_count: int = 0
    followers_count: int = 0
    daily_rank: Optional[int] = None
    topics: list = field(default_factory=list)
    product_description: Optional[str] = None
    makers: list = field(default_factory=list)

    def to_flat_dict(self) -> dict:
        """Convert to flat dictionary format matching Apify output."""
        result = {
            "type": self.type,
            "productUrl": self.product_url,
            "productName": self.product_name,
            "productTagline": self.product_tagline,
            "productThumbnailUrl": self.product_thumbnail_url,
            "websiteUrl": self.website_url,
            "votesCount": self.votes_count,
            "commentsCount": self.comments_count,
            "followersCount": self.followers_count,
            "dailyRank": self.daily_rank,
            "topics": self.topics,
            "productDescription": self.product_description,
        }

        # Add maker information with numbered keys
        for i, maker in enumerate(self.makers, start=1):
            result[f"makerName{i}"] = maker.name
            result[f"makerUsername{i}"] = maker.username
            result[f"makerHeadline{i}"] = maker.headline
            result[f"makerTwitterUrl{i}"] = maker.twitter_url
            result[f"makerProfileUrl{i}"] = maker.profile_url
            result[f"makerEmail{i}"] = maker.email
            result[f"makerEmailStatus{i}"] = maker.email_status

        return result


class ProductHuntScraper:
    """Scraper for Product Hunt products."""

    def __init__(self, timeout: int = 30, max_retries: int = 3):
        self.timeout = timeout
        self.max_retries = max_retries
        self.client = httpx.Client(
            headers=DEFAULT_HEADERS,
            timeout=timeout,
            follow_redirects=True,
        )

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def close(self):
        """Close the HTTP client."""
        self.client.close()

    def _make_request(self, url: str, method: str = "GET", **kwargs) -> httpx.Response:
        """Make HTTP request with retry logic."""
        last_error = None
        for attempt in range(self.max_retries):
            try:
                if method == "GET":
                    response = self.client.get(url, **kwargs)
                elif method == "POST":
                    response = self.client.post(url, **kwargs)
                else:
                    raise ValueError(f"Unsupported method: {method}")
                response.raise_for_status()
                return response
            except httpx.HTTPError as e:
                last_error = e
                if attempt < self.max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
        raise last_error

    def _graphql_query(self, query: str, variables: dict = None) -> dict:
        """Execute a GraphQL query."""
        payload = {
            "query": query,
            "variables": variables or {},
        }
        response = self._make_request(GRAPHQL_URL, method="POST", json=payload)
        return response.json()

    def scrape_product_page(self, url: str) -> ProductData:
        """Scrape a single product page using HTML parsing."""
        response = self._make_request(url)
        soup = BeautifulSoup(response.text, "lxml")

        product = ProductData()
        product.product_url = url

        # Extract product name from various sources
        title_tag = soup.find("h1")
        if title_tag:
            product.product_name = title_tag.get_text(strip=True)

        # Extract tagline
        tagline_meta = soup.find("meta", {"name": "description"})
        if tagline_meta:
            product.product_tagline = tagline_meta.get("content", "")

        # Try to find structured data
        script_tags = soup.find_all("script", {"type": "application/ld+json"})
        for script in script_tags:
            try:
                data = json.loads(script.string)
                if isinstance(data, dict):
                    if data.get("@type") == "SoftwareApplication":
                        product.product_name = data.get("name", product.product_name)
                        product.product_description = data.get("description", "")
                        if "aggregateRating" in data:
                            rating = data["aggregateRating"]
                            product.votes_count = rating.get("ratingCount", 0)
            except (json.JSONDecodeError, TypeError):
                continue

        # Extract thumbnail from og:image
        og_image = soup.find("meta", {"property": "og:image"})
        if og_image:
            product.product_thumbnail_url = og_image.get("content")

        # Extract data from Next.js props if available
        self._extract_nextjs_data(soup, product)

        return product

    def _extract_nextjs_data(self, soup: BeautifulSoup, product: ProductData):
        """Extract data from Next.js __NEXT_DATA__ script."""
        next_data_script = soup.find("script", {"id": "__NEXT_DATA__"})
        if not next_data_script or not next_data_script.string:
            return

        try:
            next_data = json.loads(next_data_script.string)
            props = next_data.get("props", {}).get("pageProps", {})

            # Navigate to product data
            post_data = props.get("post") or props.get("product")
            if not post_data:
                # Try apolloState
                apollo_state = props.get("apolloState", {})
                for key, value in apollo_state.items():
                    if key.startswith("Post:") and isinstance(value, dict):
                        post_data = value
                        break

            if post_data:
                self._parse_post_data(post_data, product)

        except (json.JSONDecodeError, KeyError, TypeError):
            pass

    def _parse_post_data(self, post_data: dict, product: ProductData):
        """Parse product data from post object."""
        product.product_name = post_data.get("name", product.product_name)
        product.product_tagline = post_data.get("tagline", product.product_tagline)
        product.product_description = post_data.get("description", product.product_description)
        product.votes_count = post_data.get("votesCount", 0)
        product.comments_count = post_data.get("commentsCount", 0)
        product.followers_count = post_data.get("followersCount", 0)

        # Website URL
        product.website_url = post_data.get("website") or post_data.get("url")

        # Thumbnail
        thumbnail = post_data.get("thumbnail")
        if isinstance(thumbnail, dict):
            product.product_thumbnail_url = thumbnail.get("url")
        elif isinstance(thumbnail, str):
            product.product_thumbnail_url = thumbnail

        # Daily rank
        product.daily_rank = post_data.get("dailyRank") or post_data.get("rank")

        # Topics
        topics = post_data.get("topics", [])
        if isinstance(topics, list):
            for topic in topics:
                if isinstance(topic, dict):
                    topic_name = topic.get("name")
                    if topic_name:
                        product.topics.append(topic_name)
                elif isinstance(topic, str):
                    product.topics.append(topic)

        # Makers
        makers = post_data.get("makers", [])
        if isinstance(makers, list):
            for maker_data in makers:
                maker = self._parse_maker(maker_data)
                if maker:
                    product.makers.append(maker)

    def _parse_maker(self, maker_data: dict) -> Optional[MakerInfo]:
        """Parse maker information from data."""
        if not isinstance(maker_data, dict):
            return None

        maker = MakerInfo()
        maker.name = maker_data.get("name")
        maker.username = maker_data.get("username")
        maker.headline = maker_data.get("headline")

        # Profile URL
        if maker.username:
            maker.profile_url = f"https://www.producthunt.com/@{maker.username}"

        # Twitter URL
        twitter_username = maker_data.get("twitterUsername")
        if twitter_username:
            maker.twitter_url = f"https://twitter.com/{twitter_username}"

        # Email (if available)
        maker.email = maker_data.get("email")
        maker.email_status = maker_data.get("emailStatus")

        return maker

    def scrape_homepage_products(self, date: str = None, limit: int = 20) -> list:
        """
        Scrape products from homepage or a specific date.

        Args:
            date: Date in YYYY-MM-DD format (optional, defaults to today)
            limit: Maximum number of products to scrape

        Returns:
            List of ProductData objects
        """
        # GraphQL query to get posts
        query = """
        query HomePage($date: DateTime, $first: Int) {
            posts(first: $first, postedAfter: $date, postedBefore: $date) {
                edges {
                    node {
                        id
                        slug
                        name
                        tagline
                        description
                        url
                        website
                        votesCount
                        commentsCount
                        dailyRank
                        thumbnail {
                            url
                        }
                        topics {
                            edges {
                                node {
                                    name
                                }
                            }
                        }
                        makers {
                            id
                            name
                            username
                            headline
                            twitterUsername
                        }
                    }
                }
            }
        }
        """

        variables = {"first": limit}
        if date:
            variables["date"] = date

        try:
            result = self._graphql_query(query, variables)
            posts = result.get("data", {}).get("posts", {}).get("edges", [])

            products = []
            for edge in posts:
                node = edge.get("node", {})
                product = self._node_to_product(node)
                products.append(product)

            return products
        except Exception:
            # Fallback to HTML scraping
            return self._scrape_homepage_html(limit)

    def _node_to_product(self, node: dict) -> ProductData:
        """Convert GraphQL node to ProductData."""
        product = ProductData()

        slug = node.get("slug", "")
        product.product_url = f"https://www.producthunt.com/posts/{slug}" if slug else None
        product.product_name = node.get("name")
        product.product_tagline = node.get("tagline")
        product.product_description = node.get("description")
        product.website_url = node.get("website") or node.get("url")
        product.votes_count = node.get("votesCount", 0)
        product.comments_count = node.get("commentsCount", 0)
        product.daily_rank = node.get("dailyRank")

        # Thumbnail
        thumbnail = node.get("thumbnail", {})
        if isinstance(thumbnail, dict):
            product.product_thumbnail_url = thumbnail.get("url")

        # Topics
        topics_edges = node.get("topics", {}).get("edges", [])
        for edge in topics_edges:
            topic_node = edge.get("node", {})
            topic_name = topic_node.get("name")
            if topic_name:
                product.topics.append(topic_name)

        # Makers
        makers = node.get("makers", [])
        for maker_data in makers:
            maker = self._parse_maker(maker_data)
            if maker:
                product.makers.append(maker)

        return product

    def _scrape_homepage_html(self, limit: int = 20) -> list:
        """Fallback HTML scraping for homepage."""
        response = self._make_request("https://www.producthunt.com/")
        soup = BeautifulSoup(response.text, "lxml")

        products = []

        # Find product links
        product_links = soup.find_all("a", href=re.compile(r"/posts/[\w-]+"))
        seen_urls = set()

        for link in product_links:
            href = link.get("href", "")
            if href in seen_urls:
                continue
            seen_urls.add(href)

            full_url = urljoin("https://www.producthunt.com", href)
            try:
                product = self.scrape_product_page(full_url)
                products.append(product)
                if len(products) >= limit:
                    break
            except Exception:
                continue

        return products

    def scrape_leaderboard(self, period: str = "daily", limit: int = 20) -> list:
        """
        Scrape products from leaderboard.

        Args:
            period: "daily", "weekly", or "monthly"
            limit: Maximum number of products

        Returns:
            List of ProductData objects
        """
        url_map = {
            "daily": "https://www.producthunt.com/leaderboard/daily",
            "weekly": "https://www.producthunt.com/leaderboard/weekly",
            "monthly": "https://www.producthunt.com/leaderboard/monthly",
        }

        url = url_map.get(period, url_map["daily"])
        response = self._make_request(url)
        soup = BeautifulSoup(response.text, "lxml")

        products = []

        # Try to extract from Next.js data first
        next_data_script = soup.find("script", {"id": "__NEXT_DATA__"})
        if next_data_script and next_data_script.string:
            try:
                next_data = json.loads(next_data_script.string)
                props = next_data.get("props", {}).get("pageProps", {})

                posts = props.get("posts", [])
                for i, post_data in enumerate(posts[:limit]):
                    product = ProductData()
                    self._parse_post_data(post_data, product)

                    # Set rank based on position
                    product.daily_rank = i + 1

                    # Set URL if we have slug
                    slug = post_data.get("slug")
                    if slug:
                        product.product_url = f"https://www.producthunt.com/posts/{slug}"

                    products.append(product)

            except (json.JSONDecodeError, KeyError, TypeError):
                pass

        # Fallback to link scraping if needed
        if not products:
            product_links = soup.find_all("a", href=re.compile(r"/posts/[\w-]+"))
            seen_urls = set()

            for i, link in enumerate(product_links):
                if len(products) >= limit:
                    break

                href = link.get("href", "")
                if href in seen_urls:
                    continue
                seen_urls.add(href)

                full_url = urljoin("https://www.producthunt.com", href)
                try:
                    product = self.scrape_product_page(full_url)
                    product.daily_rank = i + 1
                    products.append(product)
                except Exception:
                    continue

        return products

    def search_products(self, query: str, limit: int = 20) -> list:
        """
        Search for products by query.

        Args:
            query: Search term
            limit: Maximum number of results

        Returns:
            List of ProductData objects
        """
        search_query = """
        query SearchQuery($query: String!, $first: Int) {
            search(query: $query, first: $first, types: [POST]) {
                edges {
                    node {
                        ... on Post {
                            id
                            slug
                            name
                            tagline
                            description
                            website
                            votesCount
                            commentsCount
                            thumbnail {
                                url
                            }
                            topics {
                                edges {
                                    node {
                                        name
                                    }
                                }
                            }
                            makers {
                                id
                                name
                                username
                                headline
                                twitterUsername
                            }
                        }
                    }
                }
            }
        }
        """

        variables = {
            "query": query,
            "first": limit,
        }

        try:
            result = self._graphql_query(search_query, variables)
            edges = result.get("data", {}).get("search", {}).get("edges", [])

            products = []
            for edge in edges:
                node = edge.get("node", {})
                if node:
                    product = self._node_to_product(node)
                    products.append(product)

            return products
        except Exception:
            # Fallback to URL-based search
            return self._search_html(query, limit)

    def _search_html(self, query: str, limit: int) -> list:
        """Fallback HTML-based search."""
        search_url = f"https://www.producthunt.com/search?q={query}"
        response = self._make_request(search_url)
        soup = BeautifulSoup(response.text, "lxml")

        products = []
        product_links = soup.find_all("a", href=re.compile(r"/posts/[\w-]+"))
        seen_urls = set()

        for link in product_links:
            if len(products) >= limit:
                break

            href = link.get("href", "")
            if href in seen_urls:
                continue
            seen_urls.add(href)

            full_url = urljoin("https://www.producthunt.com", href)
            try:
                product = self.scrape_product_page(full_url)
                products.append(product)
            except Exception:
                continue

        return products


def scrape_product(url: str) -> dict:
    """
    Convenience function to scrape a single product.

    Args:
        url: Product Hunt product URL

    Returns:
        Dictionary with product data in Apify-compatible format
    """
    with ProductHuntScraper() as scraper:
        product = scraper.scrape_product_page(url)
        return product.to_flat_dict()


def scrape_leaderboard(period: str = "daily", limit: int = 20) -> list:
    """
    Convenience function to scrape leaderboard.

    Args:
        period: "daily", "weekly", or "monthly"
        limit: Maximum number of products

    Returns:
        List of dictionaries with product data
    """
    with ProductHuntScraper() as scraper:
        products = scraper.scrape_leaderboard(period, limit)
        return [p.to_flat_dict() for p in products]


def search_products(query: str, limit: int = 20) -> list:
    """
    Convenience function to search products.

    Args:
        query: Search term
        limit: Maximum number of results

    Returns:
        List of dictionaries with product data
    """
    with ProductHuntScraper() as scraper:
        products = scraper.search_products(query, limit)
        return [p.to_flat_dict() for p in products]


if __name__ == "__main__":
    # Example usage
    import sys

    if len(sys.argv) > 1:
        url = sys.argv[1]
        result = scrape_product(url)
        print(json.dumps(result, indent=2))
    else:
        print("Usage: python producthunt_scraper.py <product_url>")
        print("\nExample: python producthunt_scraper.py https://www.producthunt.com/posts/some-product")
