#!/usr/bin/env python3
"""
ProductHunt Scraper - Extracts product information from ProductHunt pages

Usage:
    python producthunt_scraper.py <product_url>
    python producthunt_scraper.py <product_url> --selenium  # Use browser-based scraping

Example:
    python producthunt_scraper.py https://www.producthunt.com/posts/notion
"""

import re
import json
import argparse
import csv
import time
from typing import Dict, List, Optional, Any
from urllib.parse import urljoin

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    print("Please install required packages: pip install requests beautifulsoup4")
    exit(1)

# Optional selenium import
SELENIUM_AVAILABLE = False
try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.common.exceptions import TimeoutException, WebDriverException
    SELENIUM_AVAILABLE = True
except ImportError:
    pass


class ProductHuntScraper:
    """Scraper for extracting product information from ProductHunt pages."""

    BASE_URL = "https://www.producthunt.com"

    def __init__(self, use_selenium: bool = False):
        self.use_selenium = use_selenium and SELENIUM_AVAILABLE
        self.driver = None

        if not self.use_selenium:
            self.session = requests.Session()
            self.session.headers.update({
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'Accept-Encoding': 'gzip, deflate, br',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
                'Sec-Fetch-Dest': 'document',
                'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-Site': 'none',
                'Sec-Fetch-User': '?1',
                'Cache-Control': 'max-age=0',
            })

    def _init_selenium(self):
        """Initialize Selenium WebDriver."""
        if self.driver:
            return

        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')

        try:
            self.driver = webdriver.Chrome(options=chrome_options)
        except WebDriverException:
            # Try with explicit service
            try:
                service = Service('/usr/bin/chromedriver')
                self.driver = webdriver.Chrome(service=service, options=chrome_options)
            except Exception as e:
                print(f"Failed to initialize Selenium: {e}")
                self.use_selenium = False

    def _close_selenium(self):
        """Close Selenium WebDriver."""
        if self.driver:
            self.driver.quit()
            self.driver = None

    def extract_json_data(self, soup: BeautifulSoup) -> Optional[Dict]:
        """Extract JSON data embedded in the page's script tags."""
        # Look for Next.js data
        script_tags = soup.find_all('script', {'type': 'application/json'})
        for script in script_tags:
            try:
                data = json.loads(script.string)
                return data
            except (json.JSONDecodeError, TypeError):
                continue

        # Look for __NEXT_DATA__ script
        next_data = soup.find('script', {'id': '__NEXT_DATA__'})
        if next_data:
            try:
                return json.loads(next_data.string)
            except (json.JSONDecodeError, TypeError):
                pass

        # Look for Apollo state or other JSON data
        script_tags = soup.find_all('script')
        for script in script_tags:
            if script.string and '__APOLLO_STATE__' in script.string:
                match = re.search(r'__APOLLO_STATE__\s*=\s*({.*?});', script.string, re.DOTALL)
                if match:
                    try:
                        return json.loads(match.group(1))
                    except json.JSONDecodeError:
                        pass

        return None

    def find_nested_value(self, data: Any, key: str) -> Optional[Any]:
        """Recursively search for a key in nested dictionaries."""
        if isinstance(data, dict):
            if key in data:
                return data[key]
            for v in data.values():
                result = self.find_nested_value(v, key)
                if result is not None:
                    return result
        elif isinstance(data, list):
            for item in data:
                result = self.find_nested_value(item, key)
                if result is not None:
                    return result
        return None

    def find_all_nested_values(self, data: Any, key: str, results: List = None) -> List:
        """Recursively find all values for a key in nested structures."""
        if results is None:
            results = []

        if isinstance(data, dict):
            if key in data:
                results.append(data[key])
            for v in data.values():
                self.find_all_nested_values(v, key, results)
        elif isinstance(data, list):
            for item in data:
                self.find_all_nested_values(item, key, results)
        return results

    def extract_product_data_from_json(self, json_data: Dict) -> Dict:
        """Extract product information from JSON data."""
        product_info = {}

        # Try to find product data in various possible locations
        post_data = self.find_nested_value(json_data, 'post')
        if not post_data:
            post_data = self.find_nested_value(json_data, 'product')

        if post_data and isinstance(post_data, dict):
            product_info['tagline'] = post_data.get('tagline', '')
            product_info['description'] = post_data.get('description', '')
            product_info['votes'] = post_data.get('votesCount', post_data.get('votes_count', 0))
            product_info['comments'] = post_data.get('commentsCount', post_data.get('comments_count', 0))
            product_info['followers'] = post_data.get('followersCount', post_data.get('followers_count', 0))
            product_info['website'] = post_data.get('website', post_data.get('url', ''))
            product_info['rank'] = post_data.get('dailyRank', post_data.get('rank', ''))

            # Topics
            topics = post_data.get('topics', [])
            if topics:
                product_info['topics'] = [t.get('name', t) if isinstance(t, dict) else t for t in topics]

            # Makers
            makers = post_data.get('makers', [])
            if makers:
                product_info['makers'] = []
                for maker in makers:
                    maker_info = {
                        'name': maker.get('name', ''),
                        'username': maker.get('username', ''),
                        'twitter': maker.get('twitterUsername', maker.get('twitter_username', '')),
                        'linkedin': maker.get('linkedinUrl', maker.get('linkedin', ''))
                    }
                    product_info['makers'].append(maker_info)

        return product_info

    def scrape_from_html(self, soup: BeautifulSoup, url: str) -> Dict:
        """Scrape product information from HTML elements."""
        product_info = {
            'product_url': url,
            'tagline': '',
            'website': '',
            'votes': 0,
            'comments': 0,
            'followers': 0,
            'rank': '',
            'description': '',
            'topics': [],
            'makers': []
        }

        # Try to get tagline from meta description first
        meta_desc = soup.find('meta', {'name': 'description'})
        if meta_desc:
            product_info['tagline'] = meta_desc.get('content', '')

        # Also try og:description
        og_desc = soup.find('meta', {'property': 'og:description'})
        if og_desc and not product_info['tagline']:
            product_info['tagline'] = og_desc.get('content', '')

        # Try to find votes - look for specific patterns
        vote_patterns = [
            r'(\d+)\s*upvotes?',
            r'(\d+)\s*votes?',
        ]
        page_text = soup.get_text()
        for pattern in vote_patterns:
            match = re.search(pattern, page_text, re.I)
            if match:
                product_info['votes'] = int(match.group(1))
                break

        # Look for vote count in buttons or specific elements
        vote_elements = soup.find_all(['button', 'div', 'span'],
            class_=re.compile(r'vote|upvote', re.I))
        for elem in vote_elements:
            text = elem.get_text(strip=True)
            match = re.search(r'(\d+)', text)
            if match:
                product_info['votes'] = int(match.group(1))
                break

        # Try to get website link - look for external links
        external_links = soup.find_all('a', href=re.compile(r'^https?://(?!.*producthunt\.com)'))
        for link in external_links:
            href = link.get('href', '')
            # Skip social media and common non-product links
            if not any(x in href.lower() for x in ['twitter.com', 'linkedin.com', 'facebook.com', 'github.com']):
                product_info['website'] = href
                break

        # Look for rank
        rank_match = re.search(r'#(\d+)\s*(?:Product of the Day|today)', page_text, re.I)
        if rank_match:
            product_info['rank'] = f"#{rank_match.group(1)}"

        # Look for topics/tags
        topic_elements = soup.find_all('a', href=re.compile(r'/topics/'))
        product_info['topics'] = list(set([t.get_text(strip=True) for t in topic_elements if t.get_text(strip=True)]))

        # Try to find makers
        maker_links = soup.find_all('a', href=re.compile(r'/@[\w-]+'))
        seen_usernames = set()
        for link in maker_links:
            href = link.get('href', '')
            username_match = re.search(r'/@([\w-]+)', href)
            if username_match:
                username = username_match.group(1)
                if username not in seen_usernames:
                    seen_usernames.add(username)
                    name = link.get_text(strip=True) or username
                    product_info['makers'].append({
                        'name': name,
                        'username': username,
                        'twitter': '',
                        'linkedin': ''
                    })

        return product_info

    def fetch_with_requests(self, url: str) -> Optional[str]:
        """Fetch page content using requests."""
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            print(f"Requests error: {e}")
            return None

    def fetch_with_selenium(self, url: str) -> Optional[str]:
        """Fetch page content using Selenium."""
        self._init_selenium()
        if not self.driver:
            return None

        try:
            self.driver.get(url)
            # Wait for page to load
            time.sleep(3)

            # Scroll to load dynamic content
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight / 2);")
            time.sleep(1)

            return self.driver.page_source
        except Exception as e:
            print(f"Selenium error: {e}")
            return None

    def scrape_product(self, url: str) -> Dict:
        """
        Scrape product information from a ProductHunt URL.

        Args:
            url: The ProductHunt product URL

        Returns:
            Dictionary containing product information
        """
        print(f"Fetching: {url}")

        html_content = None

        # Try Selenium first if requested
        if self.use_selenium:
            print("Using Selenium browser automation...")
            html_content = self.fetch_with_selenium(url)

        # Fall back to requests if Selenium fails or not used
        if not html_content:
            print("Using requests library...")
            html_content = self.fetch_with_requests(url)

        if not html_content:
            return {'error': 'Failed to fetch page content', 'product_url': url}

        soup = BeautifulSoup(html_content, 'html.parser')

        # Initialize with URL
        product_info = {'product_url': url}

        # Try to extract from JSON first (more reliable)
        json_data = self.extract_json_data(soup)
        if json_data:
            json_extracted = self.extract_product_data_from_json(json_data)
            product_info.update(json_extracted)

        # Fill in missing data from HTML
        html_extracted = self.scrape_from_html(soup, url)
        for key, value in html_extracted.items():
            if key not in product_info or not product_info.get(key):
                product_info[key] = value

        # Ensure all expected fields exist
        expected_fields = [
            'product_url', 'tagline', 'website', 'votes', 'comments',
            'followers', 'rank', 'description', 'topics', 'makers'
        ]
        for field in expected_fields:
            if field not in product_info:
                product_info[field] = '' if field not in ['votes', 'comments', 'followers'] else 0
                if field in ['topics', 'makers']:
                    product_info[field] = []

        return product_info

    def format_output(self, product_info: Dict) -> str:
        """Format product information for display."""
        output_lines = [
            "=" * 60,
            "PRODUCT HUNT SCRAPER RESULTS",
            "=" * 60,
            "",
            f"1. Product URL: {product_info.get('product_url', 'N/A')}",
            f"2. Tagline: {product_info.get('tagline', 'N/A')}",
            f"3. Website: {product_info.get('website', 'N/A')}",
            f"4. Votes: {product_info.get('votes', 'N/A')}",
            f"5. Comments: {product_info.get('comments', 'N/A')}",
            f"6. Followers: {product_info.get('followers', 'N/A')}",
            f"7. Rank: {product_info.get('rank', 'N/A')}",
        ]

        desc = product_info.get('description', 'N/A')
        if desc and len(desc) > 200:
            output_lines.append(f"8. Description: {desc[:200]}...")
        else:
            output_lines.append(f"8. Description: {desc}")

        output_lines.append(f"9. Topics: {', '.join(product_info.get('topics', [])) or 'N/A'}")

        # Add makers information
        makers = product_info.get('makers', [])
        if makers:
            for i, maker in enumerate(makers, 1):
                output_lines.extend([
                    "",
                    f"--- Maker {i} ---",
                    f"  Maker {i} Name: {maker.get('name', 'N/A')}",
                    f"  Maker {i} Username: {maker.get('username', 'N/A')}",
                    f"  Maker {i} LinkedIn: {maker.get('linkedin', 'N/A') or 'N/A'}",
                    f"  Maker {i} Twitter: {maker.get('twitter', 'N/A') or 'N/A'}",
                ])
        else:
            output_lines.extend([
                "",
                "--- Maker 1 ---",
                "  Maker 1 Name: N/A",
                "  Maker 1 Username: N/A",
                "  Maker 1 LinkedIn: N/A",
                "  Maker 1 Twitter: N/A",
            ])

        output_lines.append("")
        output_lines.append("=" * 60)

        return "\n".join(output_lines)

    def export_to_csv(self, product_info: Dict, filename: str = "producthunt_data.csv"):
        """Export product information to CSV file."""
        # Flatten makers data
        flat_data = {
            'product_url': product_info.get('product_url', ''),
            'tagline': product_info.get('tagline', ''),
            'website': product_info.get('website', ''),
            'votes': product_info.get('votes', 0),
            'comments': product_info.get('comments', 0),
            'followers': product_info.get('followers', 0),
            'rank': product_info.get('rank', ''),
            'description': product_info.get('description', ''),
            'topics': ', '.join(product_info.get('topics', [])),
        }

        # Add maker fields (support up to 5 makers)
        makers = product_info.get('makers', [])
        for i in range(5):
            prefix = f'maker_{i+1}_'
            if i < len(makers):
                flat_data[f'{prefix}name'] = makers[i].get('name', '')
                flat_data[f'{prefix}username'] = makers[i].get('username', '')
                flat_data[f'{prefix}linkedin'] = makers[i].get('linkedin', '')
                flat_data[f'{prefix}twitter'] = makers[i].get('twitter', '')
            else:
                flat_data[f'{prefix}name'] = ''
                flat_data[f'{prefix}username'] = ''
                flat_data[f'{prefix}linkedin'] = ''
                flat_data[f'{prefix}twitter'] = ''

        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=flat_data.keys())
            writer.writeheader()
            writer.writerow(flat_data)

        print(f"Data exported to {filename}")

    def export_to_json(self, product_info: Dict, filename: str = "producthunt_data.json"):
        """Export product information to JSON file."""
        with open(filename, 'w', encoding='utf-8') as jsonfile:
            json.dump(product_info, jsonfile, indent=2, ensure_ascii=False)

        print(f"Data exported to {filename}")

    def __del__(self):
        """Cleanup on destruction."""
        self._close_selenium()


def main():
    parser = argparse.ArgumentParser(
        description='Scrape product information from ProductHunt pages'
    )
    parser.add_argument(
        'url',
        help='ProductHunt product URL (e.g., https://www.producthunt.com/posts/notion)'
    )
    parser.add_argument(
        '--selenium',
        action='store_true',
        help='Use Selenium for browser-based scraping (more reliable but slower)'
    )
    parser.add_argument(
        '--csv',
        action='store_true',
        help='Export results to CSV file'
    )
    parser.add_argument(
        '--json',
        action='store_true',
        help='Export results to JSON file'
    )
    parser.add_argument(
        '--output',
        '-o',
        default='producthunt_data',
        help='Output filename (without extension)'
    )

    args = parser.parse_args()

    # Validate URL
    if 'producthunt.com' not in args.url:
        print("Error: Please provide a valid ProductHunt URL")
        return 1

    # Check for Selenium availability
    if args.selenium and not SELENIUM_AVAILABLE:
        print("Warning: Selenium not available. Install with: pip install selenium")
        print("Falling back to requests-based scraping...")

    # Initialize scraper and fetch data
    scraper = ProductHuntScraper(use_selenium=args.selenium)
    product_info = scraper.scrape_product(args.url)

    # Display results
    print(scraper.format_output(product_info))

    # Export if requested
    if args.csv:
        scraper.export_to_csv(product_info, f"{args.output}.csv")

    if args.json:
        scraper.export_to_json(product_info, f"{args.output}.json")

    return 0


if __name__ == '__main__':
    exit(main())
