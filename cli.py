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
    help="Scrape products from Product Hunt",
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


@app.command()
def product(
    url: str = typer.Argument(..., help="Product Hunt product URL"),
    output: Optional[str] = typer.Option(None, "-o", "--output", help="Output file path"),
    format: str = typer.Option("json", "-f", "--format", help="Output format: json, jsonl"),
):
    """Scrape a single product by URL."""
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        progress.add_task(description="Scraping product...", total=None)

        with ProductHuntScraper() as scraper:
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
):
    """Scrape products from the leaderboard."""
    if period not in ["daily", "weekly", "monthly"]:
        console.print("[red]Invalid period. Use: daily, weekly, monthly[/red]")
        raise typer.Exit(1)

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        progress.add_task(description=f"Scraping {period} leaderboard...", total=None)

        with ProductHuntScraper() as scraper:
            products = scraper.scrape_leaderboard(period, limit)
            results = [p.to_flat_dict() for p in products]

    if table:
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
):
    """Search for products by query."""
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        progress.add_task(description=f"Searching for '{query}'...", total=None)

        with ProductHuntScraper() as scraper:
            products = scraper.search_products(query, limit)
            results = [p.to_flat_dict() for p in products]

    if table:
        display_table(results)
    else:
        save_results(results, output, format)


@app.command()
def batch(
    input_file: str = typer.Argument(..., help="File with URLs (one per line)"),
    output: Optional[str] = typer.Option(None, "-o", "--output", help="Output file path"),
    format: str = typer.Option("json", "-f", "--format", help="Output format: json, jsonl"),
    delay: float = typer.Option(1.0, "-d", "--delay", help="Delay between requests in seconds"),
):
    """Scrape multiple products from a file of URLs."""
    import time

    urls = Path(input_file).read_text().strip().split("\n")
    urls = [u.strip() for u in urls if u.strip()]

    console.print(f"[cyan]Found {len(urls)} URLs to scrape[/cyan]")

    results = []
    with ProductHuntScraper() as scraper:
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
):
    """Scrape products from the homepage."""
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        progress.add_task(description="Scraping homepage...", total=None)

        with ProductHuntScraper() as scraper:
            products = scraper.scrape_homepage_products(limit=limit)
            results = [p.to_flat_dict() for p in products]

    if table:
        display_table(results)
    else:
        save_results(results, output, format)


if __name__ == "__main__":
    app()
