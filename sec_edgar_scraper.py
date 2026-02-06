#!/usr/bin/env python3
"""
SEC EDGAR Scraper
Fetches and parses SEC filings (10-K, 10-Q, 8-K) from EDGAR database
"""

import requests
import json
import sqlite3
import re
import time
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from bs4 import BeautifulSoup
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class SECEdgarScraper:
    """Scraper for SEC EDGAR filings"""
    
    def __init__(self, db_file: str = "otc_stocks.db"):
        self.db_file = db_file
        self.base_url = "https://www.sec.gov"
        self.headers = {
            'User-Agent': 'OTC Markets Debt Analyzer contact@otcviewer.com',
            'Accept-Encoding': 'gzip, deflate',
            'Host': 'www.sec.gov'
        }
        self.rate_limit_delay = 0.11  # 10 requests per second max
        self._init_database()
    
    def _init_database(self):
        """Initialize database tables for SEC data"""
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        
        # SEC Filings table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sec_filings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                cik TEXT NOT NULL,
                form_type TEXT NOT NULL,
                filing_date DATE NOT NULL,
                period_end_date DATE,
                accession_number TEXT UNIQUE NOT NULL,
                filing_url TEXT,
                filing_html TEXT,
                parsed_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Debt Analysis table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS debt_analysis (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                filing_id INTEGER,
                analysis_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                total_debt REAL,
                long_term_debt REAL,
                short_term_debt REAL,
                convertible_debt REAL,
                debt_due_6months REAL,
                debt_due_1year REAL,
                debt_due_2years REAL,
                nearest_maturity_date DATE,
                debt_to_equity REAL,
                debt_to_revenue REAL,
                interest_coverage REAL,
                risk_level TEXT CHECK(risk_level IN ('LOW', 'MEDIUM', 'HIGH', 'CRITICAL')),
                risk_factors TEXT,
                data_quality TEXT CHECK(data_quality IN ('COMPLETE', 'PARTIAL', 'OUTDATED')),
                last_filing_date DATE,
                FOREIGN KEY (filing_id) REFERENCES sec_filings(id)
            )
        ''')
        
        # Indices
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_filings_symbol ON sec_filings(symbol)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_debt_symbol ON debt_analysis(symbol)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_filings_date ON sec_filings(filing_date)')
        
        # Update stocks table to include CIK
        try:
            cursor.execute('ALTER TABLE stocks ADD COLUMN cik TEXT')
        except sqlite3.OperationalError:
            pass  # Column already exists
        
        try:
            cursor.execute('ALTER TABLE stocks ADD COLUMN has_filings BOOLEAN DEFAULT 0')
        except sqlite3.OperationalError:
            pass
        
        try:
            cursor.execute('ALTER TABLE stocks ADD COLUMN last_filing_check TIMESTAMP')
        except sqlite3.OperationalError:
            pass
        
        try:
            cursor.execute('ALTER TABLE stocks ADD COLUMN debt_risk_level TEXT')
        except sqlite3.OperationalError:
            pass
        
        conn.commit()
        conn.close()
        logger.info("Database initialized successfully")
    
    def get_cik_from_ticker(self, ticker: str) -> Optional[str]:
        """
        Get CIK (Central Index Key) from ticker symbol
        
        Args:
            ticker: Stock ticker symbol
        
        Returns:
            CIK string or None if not found
        """
        try:
            # Use SEC's company tickers JSON endpoint
            url = "https://www.sec.gov/files/company_tickers.json"
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            
            companies = response.json()
            
            # Search for ticker
            ticker_upper = ticker.upper()
            for company_data in companies.values():
                if company_data.get('ticker', '').upper() == ticker_upper:
                    cik = str(company_data['cik_str']).zfill(10)  # Pad with zeros
                    logger.info(f"Found CIK {cik} for ticker {ticker}")
                    return cik
            
            logger.warning(f"No CIK found for ticker {ticker}")
            return None
            
        except Exception as e:
            logger.error(f"Error getting CIK for {ticker}: {e}")
            return None
    
    def fetch_company_filings(self, cik: str, form_types: List[str] = None) -> List[Dict]:
        """
        Fetch recent filings for a company
        
        Args:
            cik: Company CIK
            form_types: List of form types to fetch (e.g., ['10-K', '10-Q'])
        
        Returns:
            List of filing dictionaries
        """
        if form_types is None:
            form_types = ['10-K', '10-Q', '8-K']
        
        try:
            time.sleep(self.rate_limit_delay)
            
            url = f"https://data.sec.gov/submissions/CIK{cik}.json"
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            
            data = response.json()
            recent_filings = data.get('filings', {}).get('recent', {})
            
            filings = []
            accession_numbers = recent_filings.get('accessionNumber', [])
            filing_dates = recent_filings.get('filingDate', [])
            forms = recent_filings.get('form', [])
            primary_documents = recent_filings.get('primaryDocument', [])
            
            for i in range(len(accession_numbers)):
                form_type = forms[i]
                if form_type in form_types:
                    filing = {
                        'accession_number': accession_numbers[i],
                        'filing_date': filing_dates[i],
                        'form_type': form_type,
                        'primary_document': primary_documents[i] if i < len(primary_documents) else None,
                        'cik': cik
                    }
                    filings.append(filing)
            
            logger.info(f"Found {len(filings)} filings for CIK {cik}")
            return filings[:10]  # Return only 10 most recent
            
        except Exception as e:
            logger.error(f"Error fetching filings for CIK {cik}: {e}")
            return []
    
    def download_filing(self, filing: Dict) -> Optional[str]:
        """
        Download filing HTML content
        
        Args:
            filing: Filing dictionary with accession_number and cik
        
        Returns:
            HTML content string or None
        """
        try:
            time.sleep(self.rate_limit_delay)
            
            cik = filing['cik']
            accession = filing['accession_number'].replace('-', '')
            primary_doc = filing.get('primary_document')
            
            if not primary_doc:
                logger.warning(f"No primary document for {filing['accession_number']}")
                return None
            
            url = f"{self.base_url}/Archives/edgar/data/{cik}/{accession}/{primary_doc}"
            
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            
            logger.info(f"Downloaded filing {filing['accession_number']}")
            return response.text
            
        except Exception as e:
            logger.error(f"Error downloading filing: {e}")
            return None
    
    def parse_financial_tables(self, html: str) -> Dict[str, float]:
        """
        Parse financial data from filing HTML
        
        Args:
            html: Filing HTML content
        
        Returns:
            Dictionary of financial metrics
        """
        try:
            soup = BeautifulSoup(html, 'lxml')
            financial_data = {}
            
            # Common debt-related terms to search for
            debt_terms = [
                r'long[- ]?term debt',
                r'short[- ]?term debt',
                r'current portion.*debt',
                r'convertible.*notes',
                r'convertible.*debt',
                r'notes payable',
                r'total debt',
                r'total liabilities',
            ]
            
            # Find all table cells
            cells = soup.find_all(['td', 'th'])
            
            for cell in cells:
                text = cell.get_text().strip().lower()
                
                # Check if cell contains debt terminology
                for term_pattern in debt_terms:
                    if re.search(term_pattern, text):
                        # Look for numeric value in nearby cells
                        next_cell = cell.find_next_sibling(['td'])
                        if next_cell:
                            value_text = next_cell.get_text().strip()
                            # Extract number (handle parentheses for negatives, commas, etc.)
                            value = self._extract_number(value_text)
                            if value is not None:
                                key = re.sub(r'[^a-z]', '_', text)
                                financial_data[key] = value
            
            return financial_data
            
        except Exception as e:
            logger.error(f"Error parsing financial tables: {e}")
            return {}
    
    def _extract_number(self, text: str) -> Optional[float]:
        """Extract numeric value from text"""
        try:
            # Remove common formatting
            text = text.replace('$', '').replace(',', '').replace(' ', '')
            
            # Handle parentheses (negative numbers)
            is_negative = '(' in text
            text = text.replace('(', '').replace(')', '')
            
            # Extract number
            match = re.search(r'[\d.]+', text)
            if match:
                value = float(match.group())
                
                # Handle thousands/millions notation
                if 'million' in text.lower() or 'mm' in text.lower():
                    value *= 1_000_000
                elif 'thousand' in text.lower():
                    value *= 1_000
                
                return -value if is_negative else value
            
            return None
        except:
            return None
    
    def save_filing(self, symbol: str, filing: Dict, html: str = None) -> int:
        """
        Save filing to database
        
        Returns:
            Filing ID
        """
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO sec_filings 
            (symbol, cik, form_type, filing_date, accession_number, filing_url, filing_html, parsed_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            symbol,
            filing['cik'],
            filing['form_type'],
            filing['filing_date'],
            filing['accession_number'],
            self._get_filing_url(filing),
            html,
            datetime.now()
        ))
        
        filing_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return filing_id
    
    def _get_filing_url(self, filing: Dict) -> str:
        """Generate SEC filing viewer URL"""
        cik = filing['cik']
        accession = filing['accession_number']
        return f"{self.base_url}/cgi-bin/viewer?action=view&cik={cik}&accession_number={accession}"
    
    def enrich_stock_with_sec_data(self, symbol: str) -> bool:
        """
        Fetch and save SEC data for a stock
        
        Args:
            symbol: Stock ticker
        
        Returns:
            True if successful
        """
        logger.info(f"Enriching {symbol} with SEC data")
        
        # Get CIK
        cik = self.get_cik_from_ticker(symbol)
        if not cik:
            return False
        
        # Update stock with CIK
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        cursor.execute('UPDATE stocks SET cik = ?, last_filing_check = ? WHERE symbol = ?',
                      (cik, datetime.now(), symbol))
        conn.commit()
        conn.close()
        
        # Fetch filings
        filings = self.fetch_company_filings(cik)
        if not filings:
            return False
        
        # Save most recent filings
        for filing in filings[:5]:  # Save top 5
            html = self.download_filing(filing)
            self.save_filing(symbol, filing, html)
        
        # Mark stock as having filings
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        cursor.execute('UPDATE stocks SET has_filings = 1 WHERE symbol = ?', (symbol,))
        conn.commit()
        conn.close()
        
        logger.info(f"Successfully enriched {symbol}")
        return True
    
    def enrich_all_stocks(self, limit: int = None):
        """
        Enrich all stocks in database with SEC data
        
        Args:
            limit: Maximum number of stocks to process
        """
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        
        # Get stocks without SEC data
        query = '''
            SELECT DISTINCT symbol FROM stocks 
            WHERE (cik IS NULL OR last_filing_check IS NULL 
                   OR last_filing_check < datetime('now', '-30 days'))
            ORDER BY symbol
        '''
        
        if limit:
            query += f' LIMIT {limit}'
        
        cursor.execute(query)
        stocks = cursor.fetchall()
        conn.close()
        
        logger.info(f"Enriching {len(stocks)} stocks with SEC data")
        
        success_count = 0
        for i, (symbol,) in enumerate(stocks, 1):
            logger.info(f"[{i}/{len(stocks)}] Processing {symbol}")
            if self.enrich_stock_with_sec_data(symbol):
                success_count += 1
            
            # Rate limiting
            time.sleep(self.rate_limit_delay)
        
        logger.info(f"Enrichment complete: {success_count}/{len(stocks)} successful")


def main():
    """Main function for testing"""
    import argparse
    
    parser = argparse.ArgumentParser(description='SEC EDGAR Scraper')
    parser.add_argument('--test', action='store_true', help='Test with sample ticker')
    parser.add_argument('--ticker', type=str, help='Specific ticker to enrich')
    parser.add_argument('--enrich-all', action='store_true', help='Enrich all stocks')
    parser.add_argument('--limit', type=int, default=10, help='Limit number of stocks')
    
    args = parser.parse_args()
    
    scraper = SECEdgarScraper()
    
    if args.test or args.ticker:
        ticker = args.ticker or 'AAPL'
        print(f"\n{'='*60}")
        print(f"Testing SEC scraper with {ticker}")
        print(f"{'='*60}\n")
        
        success = scraper.enrich_stock_with_sec_data(ticker)
        print(f"\nResult: {'Success' if success else 'Failed'}")
    
    elif args.enrich_all:
        scraper.enrich_all_stocks(limit=args.limit)


if __name__ == "__main__":
    main()
