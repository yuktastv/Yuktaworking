#!/usr/bin/env python3
"""
Example usage of the Product Hunt Scraper

This script demonstrates various ways to use the scraper.
"""

import json
from producthunt_scraper import (
    ProductHuntScraper,
    scrape_product,
    scrape_leaderboard,
    search_products,
)


def example_single_product():
    """Example: Scrape a single product by URL."""
    print("=" * 60)
    print("Example 1: Scrape a single product")
    print("=" * 60)

    url = "https://www.producthunt.com/posts/notion"  # Example URL

    with ProductHuntScraper() as scraper:
        product = scraper.scrape_product_page(url)
        result = product.to_flat_dict()

    print(json.dumps(result, indent=2))
    print()


def example_leaderboard():
    """Example: Scrape daily leaderboard."""
    print("=" * 60)
    print("Example 2: Scrape daily leaderboard (top 5)")
    print("=" * 60)

    results = scrape_leaderboard(period="daily", limit=5)

    for i, product in enumerate(results, 1):
        print(f"\n{i}. {product['productName']}")
        print(f"   Tagline: {product['productTagline']}")
        print(f"   Votes: {product['votesCount']}")
        print(f"   URL: {product['productUrl']}")

    print()


def example_search():
    """Example: Search for products."""
    print("=" * 60)
    print("Example 3: Search for 'AI' products")
    print("=" * 60)

    results = search_products(query="AI", limit=5)

    for product in results:
        print(f"\n- {product['productName']}")
        print(f"  {product['productTagline']}")
        print(f"  Topics: {', '.join(product['topics'][:3])}")

    print()


def example_with_makers():
    """Example: Get product with maker details."""
    print("=" * 60)
    print("Example 4: Product with maker information")
    print("=" * 60)

    with ProductHuntScraper() as scraper:
        products = scraper.scrape_leaderboard("daily", limit=1)

        if products:
            result = products[0].to_flat_dict()

            print(f"Product: {result['productName']}")
            print(f"Tagline: {result['productTagline']}")
            print(f"Votes: {result['votesCount']}")
            print(f"Topics: {', '.join(result['topics'])}")

            # Print maker info
            maker_num = 1
            while f"makerName{maker_num}" in result:
                print(f"\nMaker {maker_num}:")
                print(f"  Name: {result.get(f'makerName{maker_num}')}")
                print(f"  Username: {result.get(f'makerUsername{maker_num}')}")
                print(f"  Headline: {result.get(f'makerHeadline{maker_num}')}")
                print(f"  Profile: {result.get(f'makerProfileUrl{maker_num}')}")
                print(f"  Twitter: {result.get(f'makerTwitterUrl{maker_num}')}")
                maker_num += 1

    print()


def example_export_json():
    """Example: Export results to JSON file."""
    print("=" * 60)
    print("Example 5: Export leaderboard to JSON file")
    print("=" * 60)

    results = scrape_leaderboard(period="daily", limit=10)

    output_file = "products_output.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"Exported {len(results)} products to {output_file}")
    print()


if __name__ == "__main__":
    print("\nProduct Hunt Scraper - Examples\n")

    # Uncomment the examples you want to run
    # Note: These examples make real HTTP requests to Product Hunt

    # example_single_product()
    # example_leaderboard()
    # example_search()
    # example_with_makers()
    # example_export_json()

    print("Uncomment the examples in the script to run them.")
    print("Each example demonstrates a different scraping capability.")
