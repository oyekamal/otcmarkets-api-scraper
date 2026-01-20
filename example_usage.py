#!/usr/bin/env python3
"""
Example usage of OTC Markets Scraper
"""

from otc_advanced_scraper import OTCMarketsScraper

# Example 1: Basic usage - fetch top 20 stocks
print("Example 1: Fetch top 20 stocks")
print("="*50)
scraper = OTCMarketsScraper()
stocks = scraper.fetch_stocks(page_size=20, max_pages=1)
print(f"Fetched {len(stocks)} stocks")
print(f"First stock: {stocks[0]['symbol']} - {stocks[0]['securityName']}")
print()

# Example 2: Fetch all stocks (paginated)
print("Example 2: Fetch all stocks")
print("="*50)
scraper = OTCMarketsScraper()
all_stocks = scraper.fetch_all_stocks(page_size=100)
print(f"Total stocks fetched: {len(all_stocks)}")
print()

# Example 3: Save to different formats
print("Example 3: Export data")
print("="*50)
scraper.save_to_csv(all_stocks, "my_stocks.csv")
scraper.save_to_json(all_stocks, "my_stocks.json")
scraper.save_to_database(all_stocks)
print("Data saved to CSV, JSON, and Database")
print()

# Example 4: Custom filters
print("Example 4: Fetch with custom filters")
print("="*50)
custom_scraper = OTCMarketsScraper(config_file="config.json")
# Edit config.json to change filters
us_stocks = custom_scraper.fetch_stocks(page_size=50)
print(f"Fetched {len(us_stocks)} stocks with custom filters")
