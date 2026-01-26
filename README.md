# Product Hunt Scraper

A Python-based scraper for Product Hunt that extracts comprehensive product information including details, metrics, topics, and **full maker/founder information with social links and emails**.

## Features

- **Single Product Scraping**: Scrape detailed information from any Product Hunt product URL
- **Leaderboard Scraping**: Get top products from daily, weekly, or monthly leaderboards
- **Search**: Search for products by keyword
- **Batch Processing**: Scrape multiple products from a file of URLs
- **Comprehensive Maker Information**:
  - Name, username, headline
  - Twitter, LinkedIn, GitHub, Facebook, Instagram URLs
  - Personal website
  - Email extraction from profiles
  - Follower/following counts
  - Products made count
- **Multiple Output Formats**: JSON, JSONL
- **CLI Interface**: Easy-to-use command-line interface with rich tables
- **Programmatic API**: Use as a Python library

## Installation

```bash
pip install -r requirements.txt
```

## Quick Start

### Command Line Interface

```bash
# Scrape a single product with full maker info
python cli.py product "https://www.producthunt.com/posts/notion"

# Scrape daily leaderboard
python cli.py leaderboard --period daily --limit 10

# Search for products
python cli.py search "AI tools" --limit 5

# Display makers/founders table
python cli.py leaderboard --makers

# Get only maker information from a product
python cli.py makers "https://www.producthunt.com/posts/notion"

# Disable maker profile enrichment for faster scraping
python cli.py leaderboard --no-enrich

# Export to file
python cli.py leaderboard --output products.json
```

### Python API

```python
from producthunt_scraper import ProductHuntScraper, scrape_product, scrape_leaderboard

# Scrape a single product with full maker enrichment
result = scrape_product("https://www.producthunt.com/posts/notion")
print(result)

# Scrape leaderboard
products = scrape_leaderboard(period="daily", limit=10)
for p in products:
    print(f"{p['productName']}: {p['votesCount']} votes")
    print(f"  Maker: {p.get('makerName1')} - {p.get('makerEmail1')}")

# Disable maker enrichment for faster scraping
products = scrape_leaderboard(period="daily", limit=10, enrich_makers=False)

# Using the scraper class directly
with ProductHuntScraper(enrich_maker_profiles=True) as scraper:
    products = scraper.search_products("AI", limit=5)
    for p in products:
        print(p.to_flat_dict())
```

## Output Format

The scraper produces data in a format compatible with Apify actors:

```json
{
  "type": "Product",
  "productUrl": "https://www.producthunt.com/posts/example-product",
  "productName": "Example Product",
  "productTagline": "An amazing product for everyone",
  "productThumbnailUrl": "https://ph-files.imgix.net/...",
  "websiteUrl": "https://example.com",
  "votesCount": 1254,
  "commentsCount": 312,
  "followersCount": 450,
  "dailyRank": 1,
  "topics": ["Artificial Intelligence", "SaaS", "Productivity"],
  "productDescription": "Full description of the product...",
  "makerName1": "John Doe",
  "makerUsername1": "johndoe",
  "makerHeadline1": "Founder & CEO",
  "makerTwitterUrl1": "https://twitter.com/johndoe",
  "makerLinkedinUrl1": "https://linkedin.com/in/johndoe",
  "makerGithubUrl1": "https://github.com/johndoe",
  "makerWebsiteUrl1": "https://johndoe.com",
  "makerFacebookUrl1": null,
  "makerInstagramUrl1": null,
  "makerProfileUrl1": "https://www.producthunt.com/@johndoe",
  "makerEmail1": "john@example.com",
  "makerEmailStatus1": "extracted",
  "makerFollowersCount1": 1500,
  "makerFollowingCount1": 200,
  "makerProductsMadeCount1": 5,
  "makerName2": "Jane Smith",
  "makerUsername2": "janesmith",
  ...
}
```

## CLI Commands

### `product`
Scrape a single product by URL.

```bash
python cli.py product <URL> [OPTIONS]
```

Options:
- `-o, --output FILE`: Save output to file
- `-f, --format FORMAT`: Output format (json, jsonl)
- `--enrich/--no-enrich`: Enable/disable maker profile scraping (default: enabled)

### `leaderboard`
Scrape products from the leaderboard.

```bash
python cli.py leaderboard [OPTIONS]
```

Options:
- `-p, --period PERIOD`: Period (daily, weekly, monthly)
- `-l, --limit N`: Maximum number of products
- `-o, --output FILE`: Save output to file
- `-t, --table`: Display products as formatted table
- `--makers`: Display makers table with social links
- `--enrich/--no-enrich`: Enable/disable maker profile scraping

### `search`
Search for products by query.

```bash
python cli.py search <QUERY> [OPTIONS]
```

Options:
- `-l, --limit N`: Maximum number of results
- `-o, --output FILE`: Save output to file
- `-t, --table`: Display as formatted table
- `--makers`: Display makers table
- `--enrich/--no-enrich`: Enable/disable maker profile scraping

### `batch`
Scrape multiple products from a file of URLs.

```bash
python cli.py batch <INPUT_FILE> [OPTIONS]
```

Options:
- `-o, --output FILE`: Save output to file
- `-d, --delay SECONDS`: Delay between requests (default: 1.0)
- `--enrich/--no-enrich`: Enable/disable maker profile scraping

### `homepage`
Scrape products from the homepage.

```bash
python cli.py homepage [OPTIONS]
```

### `makers`
Extract only maker/founder information from a product.

```bash
python cli.py makers <URL> [OPTIONS]
```

Returns structured maker data:
```json
{
  "productName": "Example Product",
  "productUrl": "https://www.producthunt.com/posts/example",
  "makers": [
    {
      "name": "John Doe",
      "username": "johndoe",
      "headline": "Founder & CEO",
      "profileUrl": "https://www.producthunt.com/@johndoe",
      "twitterUrl": "https://twitter.com/johndoe",
      "linkedinUrl": "https://linkedin.com/in/johndoe",
      "githubUrl": "https://github.com/johndoe",
      "websiteUrl": "https://johndoe.com",
      "email": "john@example.com",
      "emailStatus": "extracted",
      "followersCount": 1500,
      "followingCount": 200,
      "productsMadeCount": 5
    }
  ]
}
```

## Configuration

Edit `config.py` to customize:

- Request timeouts and retries
- Rate limiting delays
- User agent string
- Proxy settings
- Output options

## Data Fields

### Product Fields

| Field | Description |
|-------|-------------|
| `type` | Always "Product" |
| `productUrl` | Product Hunt URL |
| `productName` | Product name |
| `productTagline` | Short tagline |
| `productThumbnailUrl` | Thumbnail image URL |
| `websiteUrl` | Product website |
| `votesCount` | Number of upvotes |
| `commentsCount` | Number of comments |
| `followersCount` | Number of followers |
| `dailyRank` | Position on daily leaderboard |
| `topics` | List of topic names |
| `productDescription` | Full description |

### Maker Fields (per maker, numbered 1, 2, 3...)

| Field | Description |
|-------|-------------|
| `makerNameN` | Maker's full name |
| `makerUsernameN` | Product Hunt username |
| `makerHeadlineN` | Bio/headline |
| `makerProfileUrlN` | Product Hunt profile URL |
| `makerTwitterUrlN` | Twitter/X profile URL |
| `makerLinkedinUrlN` | LinkedIn profile URL |
| `makerGithubUrlN` | GitHub profile URL |
| `makerWebsiteUrlN` | Personal website URL |
| `makerFacebookUrlN` | Facebook profile URL |
| `makerInstagramUrlN` | Instagram profile URL |
| `makerEmailN` | Email address (if found) |
| `makerEmailStatusN` | Email status ("extracted" or "verified") |
| `makerFollowersCountN` | Number of followers on PH |
| `makerFollowingCountN` | Number following on PH |
| `makerProductsMadeCountN` | Products launched |

## Email Extraction

The scraper uses multiple methods to extract emails:

1. **Mailto links**: Finds `mailto:` links on profile pages
2. **Regex patterns**: Searches for email patterns in page content
3. **Obfuscated emails**: Handles "name [at] domain [dot] com" patterns

Email status values:
- `"extracted"`: Email found via scraping
- `"verified"`: Email verified (from API)
- `null`: No email found

## Rate Limiting

By default, the scraper:
- Adds 0.5s delay between maker profile requests
- Uses exponential backoff for failed requests
- Caches maker profiles to avoid duplicate requests

To adjust rate limiting:
```python
scraper = ProductHuntScraper(
    enrich_maker_profiles=True,
    request_delay=1.0,  # Increase delay between requests
)
```

## Examples

See `example.py` for comprehensive usage examples.

## License

MIT License
