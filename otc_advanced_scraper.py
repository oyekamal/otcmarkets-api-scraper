#!/usr/bin/env python3
"""
Advanced OTC Markets Stock Screener Scraper
Supports all filters: markets, security types, countries, caveat emptor, industries
Can fetch multiple pages and save in optimized formats
"""

import requests
import json
import csv
import sqlite3
from datetime import datetime
from typing import List, Dict, Optional
import logging
import os
from pathlib import Path
import time

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class OTCMarketsAdvancedScraper:
    """Advanced scraper for OTC Markets with full filter support"""
    
    def __init__(self, config_file: str = "config.json"):
        self.config = self._load_config(config_file)
        self.base_url = self.config.get('api_endpoint', 
                                       'https://www.otcmarkets.com/research/stock-screener/api')
        self.headers = self.config.get('headers', {})
        self.filters = self.config.get('filters', {})
        self.settings = self.config.get('settings', {})
    
    def _load_config(self, config_file: str) -> dict:
        """Load configuration from JSON file"""
        try:
            if os.path.exists(config_file):
                with open(config_file, 'r') as f:
                    return json.load(f)
            else:
                logger.warning(f"Config file {config_file} not found, using defaults")
                return {}
        except Exception as e:
            logger.warning(f"Error loading config: {e}, using defaults")
            return {}
    
    def _build_params(self, page: int = 1, custom_filters: Optional[Dict] = None) -> dict:
        """
        Build API query parameters
        
        Args:
            page: Page number
            custom_filters: Override default filters
        
        Returns:
            Dictionary of query parameters
        """
        filters = custom_filters if custom_filters else self.filters
        
        params = {
            'pageSize': self.settings.get('pageSize', 100),
            'page': page
        }
        
        # Add market filter
        if filters.get('market'):
            params['market'] = ','.join(map(str, filters['market']))
        
        # Add security type filter
        if filters.get('securityType'):
            params['securityType'] = ','.join(filters['securityType'])
        
        # Add country filter
        if filters.get('country'):
            params['country'] = ','.join(filters['country'])
        
        # Add caveat emptor filter
        if filters.get('caveatEmptor'):
            params['ce'] = 'true'
        
        # Add industry filter
        if filters.get('industry') and len(filters['industry']) > 0:
            params['industry'] = ','.join(map(str, filters['industry']))
        
        return params
    
    def fetch_stocks(self, page: int = 1, custom_filters: Optional[Dict] = None) -> Dict:
        """
        Fetch stocks from OTC Markets API
        
        Args:
            page: Page number to fetch
            custom_filters: Optional custom filters
        
        Returns:
            Dictionary with count, pages, and stocks
        """
        try:
            params = self._build_params(page, custom_filters)
            
            logger.info(f"Fetching page {page} with filters: {params}")
            
            response = requests.get(
                self.base_url,
                headers=self.headers,
                params=params,
                timeout=self.settings.get('timeout', 30)
            )
            
            response.raise_for_status()
            
            # Handle response - may be string or dict
            if isinstance(response.json(), str):
                data = json.loads(response.json())
            else:
                data = response.json()
            
            # Handle double-encoded JSON string in stocks field
            if isinstance(data.get('stocks'), str):
                data['stocks'] = json.loads(data['stocks'])
            
            count = data.get('count', 0)
            pages = data.get('pages', 1)
            stocks = data.get('stocks', [])
            
            logger.info(f"Fetched {len(stocks)} stocks from page {page}/{pages} (Total: {count})")
            
            return {
                'count': count,
                'pages': pages,
                'stocks': stocks
            }
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching data: {e}")
            return {'count': 0, 'pages': 0, 'stocks': []}
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing JSON response: {e}")
            return {'count': 0, 'pages': 0, 'stocks': []}
    
    def fetch_all_stocks(self, custom_filters: Optional[Dict] = None) -> List[Dict]:
        """
        Fetch all stocks across all pages
        
        Args:
            custom_filters: Optional custom filters
        
        Returns:
            List of all stock dictionaries
        """
        all_stocks = []
        
        # Fetch first page to get total pages
        first_page = self.fetch_stocks(page=1, custom_filters=custom_filters)
        
        if not first_page['stocks']:
            logger.warning("No stocks found")
            return []
        
        all_stocks.extend(first_page['stocks'])
        total_pages = first_page['pages']
        max_stocks = self.settings.get('max_stocks', 1000)
        
        logger.info(f"Total pages: {total_pages}, fetching all...")
        
        # Fetch remaining pages if enabled
        if self.settings.get('fetch_all_pages', True) and total_pages > 1:
            for page in range(2, total_pages + 1):
                if len(all_stocks) >= max_stocks:
                    logger.info(f"Reached max stocks limit ({max_stocks})")
                    break
                
                time.sleep(0.5)  # Rate limiting
                
                page_data = self.fetch_stocks(page=page, custom_filters=custom_filters)
                if page_data['stocks']:
                    all_stocks.extend(page_data['stocks'])
                else:
                    break
        
        logger.info(f"Total stocks fetched: {len(all_stocks)}")
        return all_stocks
    
    def save_to_csv(self, stocks: List[Dict], filename: str = None):
        """Save stock data to CSV file"""
        if not stocks:
            logger.warning("No stocks to save")
            return
        
        if filename is None:
            filename = f"otc_stocks_{datetime.now().strftime('%Y-%m-%d_%H%M%S')}.csv"
        
        try:
            # Get all unique keys from all stocks
            all_keys = set()
            for stock in stocks:
                all_keys.update(stock.keys())
            
            fieldnames = sorted(list(all_keys))
            
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames, extrasaction='ignore')
                writer.writeheader()
                writer.writerows(stocks)
            
            logger.info(f"CSV saved to {filename} ({len(stocks)} stocks)")
            
        except Exception as e:
            logger.error(f"Error saving to CSV: {e}")
    
    def save_to_json(self, stocks: List[Dict], filename: str = None):
        """Save stock data to JSON file"""
        if not stocks:
            logger.warning("No stocks to save")
            return
        
        if filename is None:
            filename = f"otc_stocks_{datetime.now().strftime('%Y-%m-%d_%H%M%S')}.json"
        
        try:
            output_data = {
                'timestamp': datetime.now().isoformat(),
                'count': len(stocks),
                'filters': self.filters,
                'stocks': stocks
            }
            
            with open(filename, 'w', encoding='utf-8') as jsonfile:
                json.dump(output_data, jsonfile, indent=2, ensure_ascii=False)
            
            logger.info(f"JSON saved to {filename} ({len(stocks)} stocks)")
            
        except Exception as e:
            logger.error(f"Error saving to JSON: {e}")
    
    def save_to_sqlite(self, stocks: List[Dict], db_file: str = None):
        """Save stock data to SQLite database"""
        if not stocks:
            logger.warning("No stocks to save")
            return
        
        if db_file is None:
            db_file = f"otc_stocks.db"
        
        try:
            conn = sqlite3.connect(db_file)
            cursor = conn.cursor()
            
            # Create table based on first stock's keys
            if stocks:
                sample_stock = stocks[0]
                columns = ', '.join([f'"{key}" TEXT' for key in sample_stock.keys()])
                
                # Add metadata columns
                cursor.execute(f'''
                    CREATE TABLE IF NOT EXISTS stocks (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        {columns}
                    )
                ''')
                
                # Insert stocks
                keys = list(sample_stock.keys())
                placeholders = ', '.join(['?' for _ in keys])
                columns_str = ', '.join([f'"{key}"' for key in keys])
                
                for stock in stocks:
                    values = [stock.get(key) for key in keys]
                    cursor.execute(
                        f'INSERT INTO stocks ({columns_str}) VALUES ({placeholders})',
                        values
                    )
                
                conn.commit()
                logger.info(f"SQLite saved to {db_file} ({len(stocks)} stocks)")
            
            conn.close()
            
        except Exception as e:
            logger.error(f"Error saving to SQLite: {e}")
    
    def print_summary(self, stocks: List[Dict]):
        """Print summary of stocks"""
        if not stocks:
            logger.warning("No stocks to display")
            return
        
        print(f"\n{'='*100}")
        print(f"OTC Markets Stock Scraper - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*100}\n")
        print(f"Total stocks fetched: {len(stocks)}")
        
        # Count by market
        markets = {}
        for stock in stocks:
            market = stock.get('market', 'Unknown')
            markets[market] = markets.get(market, 0) + 1
        
        print(f"\nBreakdown by Market:")
        for market, count in sorted(markets.items()):
            print(f"  {market}: {count}")
        
        # Count by security type
        security_types = {}
        for stock in stocks:
            sec_type = stock.get('securityType', 'Unknown')
            security_types[sec_type] = security_types.get(sec_type, 0) + 1
        
        print(f"\nBreakdown by Security Type:")
        for sec_type, count in sorted(security_types.items(), key=lambda x: x[1], reverse=True)[:10]:
            print(f"  {sec_type}: {count}")
        
        print(f"\n{'='*100}\n")


def main():
    """Main function to run the scraper"""
    import argparse
    
    parser = argparse.ArgumentParser(description='OTC Markets Stock Scraper')
    parser.add_argument('--enrich-sec', action='store_true', help='Enrich stocks with SEC data after scraping')
    parser.add_argument('--limit', type=int, default=10, help='Limit SEC enrichment to N stocks')
    
    args = parser.parse_args()
    
    scraper = OTCMarketsAdvancedScraper()
    
    print("="*80)
    print("OTC Markets Advanced Stock Scraper")
    print("="*80)
    print("\nFetching stocks with configured filters...")
    print(f"Markets: {scraper.filters.get('market', 'All')}")
    print(f"Security Types: {len(scraper.filters.get('securityType', []))} types")
    print(f"Countries: {len(scraper.filters.get('country', []))} countries")
    print(f"Page Size: {scraper.settings.get('pageSize', 20)}")
    print("="*80 + "\n")
    
    # Fetch all stocks
    stocks = scraper.fetch_all_stocks()
    
    if stocks:
        # Display summary
        scraper.print_summary(stocks)
        
        # Save to all formats
        timestamp = datetime.now().strftime('%Y-%m-%d_%H%M%S')
        scraper.save_to_csv(stocks, f"otc_stocks_{timestamp}.csv")
        scraper.save_to_json(stocks, f"otc_stocks_{timestamp}.json")
        scraper.save_to_sqlite(stocks, "otc_stocks.db")
        
        logger.info("Scraping completed successfully!")
        
        # Optional: Enrich with SEC data
        if args.enrich_sec:
            print("\n" + "="*80)
            print("Enriching with SEC Filing Data")
            print("="*80 + "\n")
            
            try:
                from sec_edgar_scraper import SECEdgarScraper
                from debt_analyzer import DebtAnalyzer
                
                sec_scraper = SECEdgarScraper()
                analyzer = DebtAnalyzer()
                
                # Enrich limited number of stocks
                sec_scraper.enrich_all_stocks(limit=args.limit)
                
                # Analyze debt for enriched stocks
                print("\nAnalyzing debt...")
                analyzer.analyze_all_stocks()
                
                logger.info("SEC enrichment completed!")
            except Exception as e:
                logger.error(f"Error during SEC enrichment: {e}")
    else:
        logger.error("Failed to fetch stocks")


if __name__ == "__main__":
    main()
