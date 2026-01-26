#!/usr/bin/env python3
"""
Product Hunt Scraper CLI

A command-line interface for scraping Product Hunt products.
"""

import json
import sys
from pathlib import Path
from typing import Optional

try:
    import typer
    from rich.console import Console
    from rich.table import Table
    from rich.progress import Progress, SpinnerColumn, TextColumn
except ImportError:
    print("Missing dependencies. Please run: pip install typer rich")
    sys.exit(1)

from producthunt_scraper import ProductHuntScraper

app = typer.Typer(
    name="producthunt-scraper",
    help="Scrape products from Product Hunt with founder/maker information",
    add_completion=False,
)
console = Console()


def save_results(data: list, output: Optional[str], format: str):
    """Save results to file or print to stdout."""
    if format == "json":
        output_str = json.dumps(data, indent=2, ensure_ascii=False)
    elif format == "jsonl":
        output_str = "\n".join(json.dumps(item, ensure_ascii=False) for item in data)
    else:
        output_str = json.dumps(data, indent=2, ensure_ascii=False)

    if output:
        Path(output).write_text(output_str, encoding="utf-8")
        console.print(f"[green]Results saved to {output}[/green]")
    else:
        print(output_str)


def display_table(products: list):
    """Display products in a nice table format."""
    table = Table(title="Product Hunt Products", show_lines=True)
    table.add_column("Rank", style="cyan", width=6)
    table.add_column("Name", style="green", width=25)
    table.add_column("Tagline", width=40)
    table.add_column("Votes", style="yellow", justify="right", width=8)
    table.add_column("Comments", style="blue", justify="right", width=10)
    table.add_column("Topics", width=30)

    for product in products:
        rank = str(product.get("dailyRank", "-") or "-")
        name = product.get("productName", "N/A") or "N/A"
        tagline = product.get("productTagline", "")[:37] + "..." if len(product.get("productTagline", "") or "") > 40 else product.get("productTagline", "") or ""
        votes = str(product.get("votesCount", 0))
        comments = str(product.get("commentsCount", 0))
        topics = ", ".join(product.get("topics", [])[:3])

        table.add_row(rank, name, tagline, votes, comments, topics)

    console.print(table)


def display_makers_table(products: list):
    """Display maker information in a table format."""
    table = Table(title="Makers / Founders Information", show_lines=True)
    table.add_column("Product", style="green", width=20)
    table.add_column("Maker", style="cyan", width=20)
    table.add_column("Headline", width=30)
    table.add_column("Email", style="yellow", width=25)
    table.add_column("Socials", width=40)

    for product in products:
        product_name = product.get("productName", "N/A") or "N/A"

        # Iterate through makers
        maker_num = 1
        while f"makerName{maker_num}" in product:
            name = product.get(f"makerName{maker_num}") or "N/A"
            headline = product.get(f"makerHeadline{maker_num}") or ""
            headline = headline[:27] + "..." if len(headline) > 30 else headline
            email = product.get(f"makerEmail{maker_num}") or "-"

            # Collect social links
            socials = []
            if product.get(f"makerTwitterUrl{maker_num}"):
                socials.append("Twitter")
            if product.get(f"makerLinkedinUrl{maker_num}"):
                socials.append("LinkedIn")
            if product.get(f"makerGithubUrl{maker_num}"):
                socials.append("GitHub")
            if product.get(f"makerWebsiteUrl{maker_num}"):
                socials.append("Website")

            socials_str = ", ".join(socials) if socials else "-"

            table.add_row(
                product_name if maker_num == 1 else "",
                name,
                headline,
                email,
                socials_str
            )
            maker_num += 1

    console.print(table)


@app.command()
def product(
    url: str = typer.Argument(..., help="Product Hunt product URL"),
    output: Optional[str] = typer.Option(None, "-o", "--output", help="Output file path"),
    format: str = typer.Option("json", "-f", "--format", help="Output format: json, jsonl"),
    enrich: bool = typer.Option(True, "--enrich/--no-enrich", help="Scrape maker profiles for socials & emails"),
):
    """Scrape a single product by URL."""
    desc = "Scraping product" + (" with maker enrichment..." if enrich else "...")

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        progress.add_task(description=desc, total=None)

        with ProductHuntScraper(enrich_maker_profiles=enrich) as scraper:
            product_data = scraper.scrape_product_page(url)
            result = product_data.to_flat_dict()

    save_results([result], output, format)


@app.command()
def leaderboard(
    period: str = typer.Option("daily", "-p", "--period", help="Period: daily, weekly, monthly"),
    limit: int = typer.Option(20, "-l", "--limit", help="Maximum number of products"),
    output: Optional[str] = typer.Option(None, "-o", "--output", help="Output file path"),
    format: str = typer.Option("json", "-f", "--format", help="Output format: json, jsonl"),
    table: bool = typer.Option(False, "-t", "--table", help="Display as table"),
    makers_table: bool = typer.Option(False, "--makers", help="Display makers table"),
    enrich: bool = typer.Option(True, "--enrich/--no-enrich", help="Scrape maker profiles for socials & emails"),
):
    """Scrape products from the leaderboard."""
    if period not in ["daily", "weekly", "monthly"]:
        console.print("[red]Invalid period. Use: daily, weekly, monthly[/red]")
        raise typer.Exit(1)

    desc = f"Scraping {period} leaderboard" + (" with maker enrichment..." if enrich else "...")

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        progress.add_task(description=desc, total=None)

        with ProductHuntScraper(enrich_maker_profiles=enrich) as scraper:
            products = scraper.scrape_leaderboard(period, limit)
            results = [p.to_flat_dict() for p in products]

    if makers_table:
        display_makers_table(results)
    elif table:
        display_table(results)
    else:
        save_results(results, output, format)


@app.command()
def search(
    query: str = typer.Argument(..., help="Search query"),
    limit: int = typer.Option(20, "-l", "--limit", help="Maximum number of results"),
    output: Optional[str] = typer.Option(None, "-o", "--output", help="Output file path"),
    format: str = typer.Option("json", "-f", "--format", help="Output format: json, jsonl"),
    table: bool = typer.Option(False, "-t", "--table", help="Display as table"),
    makers_table: bool = typer.Option(False, "--makers", help="Display makers table"),
    enrich: bool = typer.Option(True, "--enrich/--no-enrich", help="Scrape maker profiles for socials & emails"),
):
    """Search for products by query."""
    desc = f"Searching for '{query}'" + (" with maker enrichment..." if enrich else "...")

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        progress.add_task(description=desc, total=None)

        with ProductHuntScraper(enrich_maker_profiles=enrich) as scraper:
            products = scraper.search_products(query, limit)
            results = [p.to_flat_dict() for p in products]

    if makers_table:
        display_makers_table(results)
    elif table:
        display_table(results)
    else:
        save_results(results, output, format)


@app.command()
def batch(
    input_file: str = typer.Argument(..., help="File with URLs (one per line)"),
    output: Optional[str] = typer.Option(None, "-o", "--output", help="Output file path"),
    format: str = typer.Option("json", "-f", "--format", help="Output format: json, jsonl"),
    delay: float = typer.Option(1.0, "-d", "--delay", help="Delay between requests in seconds"),
    enrich: bool = typer.Option(True, "--enrich/--no-enrich", help="Scrape maker profiles for socials & emails"),
):
    """Scrape multiple products from a file of URLs."""
    import time

    urls = Path(input_file).read_text().strip().split("\n")
    urls = [u.strip() for u in urls if u.strip()]

    console.print(f"[cyan]Found {len(urls)} URLs to scrape[/cyan]")
    if enrich:
        console.print("[cyan]Maker profile enrichment: enabled[/cyan]")

    results = []
    with ProductHuntScraper(enrich_maker_profiles=enrich) as scraper:
        for i, url in enumerate(urls, 1):
            console.print(f"[yellow]Scraping {i}/{len(urls)}:[/yellow] {url}")
            try:
                product_data = scraper.scrape_product_page(url)
                results.append(product_data.to_flat_dict())
            except Exception as e:
                console.print(f"[red]Error scraping {url}: {e}[/red]")

            if i < len(urls):
                time.sleep(delay)

    console.print(f"[green]Successfully scraped {len(results)} products[/green]")
    save_results(results, output, format)


@app.command()
def homepage(
    limit: int = typer.Option(20, "-l", "--limit", help="Maximum number of products"),
    output: Optional[str] = typer.Option(None, "-o", "--output", help="Output file path"),
    format: str = typer.Option("json", "-f", "--format", help="Output format: json, jsonl"),
    table: bool = typer.Option(False, "-t", "--table", help="Display as table"),
    makers_table: bool = typer.Option(False, "--makers", help="Display makers table"),
    enrich: bool = typer.Option(True, "--enrich/--no-enrich", help="Scrape maker profiles for socials & emails"),
):
    """Scrape products from the homepage."""
    desc = "Scraping homepage" + (" with maker enrichment..." if enrich else "...")

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        progress.add_task(description=desc, total=None)

        with ProductHuntScraper(enrich_maker_profiles=enrich) as scraper:
            products = scraper.scrape_homepage_products(limit=limit)
            results = [p.to_flat_dict() for p in products]

    if makers_table:
        display_makers_table(results)
    elif table:
        display_table(results)
    else:
        save_results(results, output, format)


@app.command()
def makers(
    url: str = typer.Argument(..., help="Product Hunt product URL"),
    output: Optional[str] = typer.Option(None, "-o", "--output", help="Output file path"),
):
    """Extract only maker/founder information from a product."""
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        progress.add_task(description="Extracting maker information...", total=None)

        with ProductHuntScraper(enrich_maker_profiles=True) as scraper:
            product_data = scraper.scrape_product_page(url)
            result = product_data.to_flat_dict()

    # Extract only maker fields
    makers_data = []
    maker_num = 1
    while f"makerName{maker_num}" in result:
        maker = {
            "name": result.get(f"makerName{maker_num}"),
            "username": result.get(f"makerUsername{maker_num}"),
            "headline": result.get(f"makerHeadline{maker_num}"),
            "profileUrl": result.get(f"makerProfileUrl{maker_num}"),
            "twitterUrl": result.get(f"makerTwitterUrl{maker_num}"),
            "linkedinUrl": result.get(f"makerLinkedinUrl{maker_num}"),
            "githubUrl": result.get(f"makerGithubUrl{maker_num}"),
            "websiteUrl": result.get(f"makerWebsiteUrl{maker_num}"),
            "facebookUrl": result.get(f"makerFacebookUrl{maker_num}"),
            "instagramUrl": result.get(f"makerInstagramUrl{maker_num}"),
            "email": result.get(f"makerEmail{maker_num}"),
            "emailStatus": result.get(f"makerEmailStatus{maker_num}"),
            "followersCount": result.get(f"makerFollowersCount{maker_num}"),
            "followingCount": result.get(f"makerFollowingCount{maker_num}"),
            "productsMadeCount": result.get(f"makerProductsMadeCount{maker_num}"),
        }
        makers_data.append(maker)
        maker_num += 1

    output_data = {
        "productName": result.get("productName"),
        "productUrl": result.get("productUrl"),
        "makers": makers_data,
    }

    if output:
        Path(output).write_text(json.dumps(output_data, indent=2), encoding="utf-8")
        console.print(f"[green]Maker data saved to {output}[/green]")
    else:
        print(json.dumps(output_data, indent=2))


if __name__ == "__main__":
    app()
