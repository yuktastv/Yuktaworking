# Product Hunt Scraper

A Python-based scraper for Product Hunt that extracts comprehensive product information including details, metrics, topics, and maker information.

## Features

- **Single Product Scraping**: Scrape detailed information from any Product Hunt product URL
- **Leaderboard Scraping**: Get top products from daily, weekly, or monthly leaderboards
- **Search**: Search for products by keyword
- **Batch Processing**: Scrape multiple products from a file of URLs
- **Maker Information**: Extract detailed maker profiles including social links
- **Multiple Output Formats**: JSON, JSONL
- **CLI Interface**: Easy-to-use command-line interface
- **Programmatic API**: Use as a Python library

## Installation

```bash
pip install -r requirements.txt
```

## Quick Start

### Command Line Interface

```bash
# Scrape a single product
python cli.py product "https://www.producthunt.com/posts/notion"

# Scrape daily leaderboard
python cli.py leaderboard --period daily --limit 10

# Search for products
python cli.py search "AI tools" --limit 5

# Export to file
python cli.py leaderboard --output products.json

# Display as table
python cli.py leaderboard --table
```

### Python API

```python
from producthunt_scraper import ProductHuntScraper, scrape_product, scrape_leaderboard

# Scrape a single product
result = scrape_product("https://www.producthunt.com/posts/notion")
print(result)

# Scrape leaderboard
products = scrape_leaderboard(period="daily", limit=10)
for p in products:
    print(f"{p['productName']}: {p['votesCount']} votes")

# Using the scraper class directly
with ProductHuntScraper() as scraper:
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
  "makerProfileUrl1": "https://www.producthunt.com/@johndoe",
  "makerEmail1": null,
  "makerEmailStatus1": null,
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

### `leaderboard`
Scrape products from the leaderboard.

```bash
python cli.py leaderboard [OPTIONS]
```

Options:
- `-p, --period PERIOD`: Period (daily, weekly, monthly)
- `-l, --limit N`: Maximum number of products
- `-o, --output FILE`: Save output to file
- `-t, --table`: Display as formatted table

### `search`
Search for products by query.

```bash
python cli.py search <QUERY> [OPTIONS]
```

Options:
- `-l, --limit N`: Maximum number of results
- `-o, --output FILE`: Save output to file
- `-t, --table`: Display as formatted table

### `batch`
Scrape multiple products from a file of URLs.

```bash
python cli.py batch <INPUT_FILE> [OPTIONS]
```

Options:
- `-o, --output FILE`: Save output to file
- `-d, --delay SECONDS`: Delay between requests (default: 1.0)

### `homepage`
Scrape products from the homepage.

```bash
python cli.py homepage [OPTIONS]
```

## Configuration

Edit `config.py` to customize:

- Request timeouts and retries
- Rate limiting delays
- User agent string
- Proxy settings
- Output options

## Data Fields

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
| `makerNameN` | Maker's name (N = 1, 2, 3...) |
| `makerUsernameN` | Maker's username |
| `makerHeadlineN` | Maker's headline/bio |
| `makerTwitterUrlN` | Maker's Twitter URL |
| `makerProfileUrlN` | Maker's Product Hunt profile |
| `makerEmailN` | Maker's email (if available) |
| `makerEmailStatusN` | Email verification status |

## Examples

See `example.py` for comprehensive usage examples.

## License

MIT License
