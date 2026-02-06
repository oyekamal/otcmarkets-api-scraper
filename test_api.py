#!/usr/bin/env python3
"""
Comprehensive API Test Suite
Tests all endpoints and validates responses
"""

import requests
import sys
import time
from datetime import datetime
from typing import Dict, List, Tuple

# Configuration
API_BASE_URL = "http://localhost:5000/api"
FRONTEND_URL = "http://localhost:3000"
TEST_SYMBOLS = ["AABVF", "RWCI", "AAPL"]  # Mix of OTC and regular stocks

# ANSI color codes
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'


class APITester:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.warnings = 0
        self.start_time = time.time()
    
    def print_header(self, text: str):
        """Print section header"""
        print(f"\n{BLUE}{'='*60}{RESET}")
        print(f"{BLUE}{text}{RESET}")
        print(f"{BLUE}{'='*60}{RESET}\n")
    
    def print_test(self, name: str, passed: bool, message: str = ""):
        """Print test result"""
        if passed:
            print(f"  {GREEN}✓{RESET} {name}")
            if message:
                print(f"    {message}")
            self.passed += 1
        else:
            print(f"  {RED}✗{RESET} {name}")
            if message:
                print(f"    {RED}{message}{RESET}")
            self.failed += 1
    
    def print_warning(self, message: str):
        """Print warning message"""
        print(f"  {YELLOW}⚠{RESET} {message}")
        self.warnings += 1
    
    def print_info(self, message: str):
        """Print info message"""
        print(f"    {message}")
    
    def test_health(self) -> bool:
        """Test health check endpoint"""
        self.print_header("Testing Health Check")
        
        try:
            response = requests.get(f"{API_BASE_URL}/health", timeout=5)
            data = response.json()
            
            self.print_test(
                "Health endpoint responds",
                response.status_code == 200,
                f"Status: {response.status_code}"
            )
            
            self.print_test(
                "Health status is healthy",
                data.get('status') == 'healthy',
                f"Status: {data.get('status')}"
            )
            
            self.print_test(
                "Response includes timestamp",
                'timestamp' in data,
                f"Timestamp: {data.get('timestamp')}"
            )
            
            return response.status_code == 200
        
        except requests.exceptions.ConnectionError:
            self.print_test("Health endpoint responds", False, "Connection refused - Is the API server running?")
            return False
        except Exception as e:
            self.print_test("Health endpoint responds", False, str(e))
            return False
    
    def test_stocks_list(self) -> bool:
        """Test stocks listing endpoint"""
        self.print_header("Testing Stocks List")
        
        try:
            # Test basic listing
            response = requests.get(f"{API_BASE_URL}/stocks?limit=10", timeout=10)
            data = response.json()
            
            self.print_test(
                "Stocks endpoint responds",
                response.status_code == 200,
                f"Status: {response.status_code}"
            )
            
            self.print_test(
                "Response includes count",
                'count' in data,
                f"Total stocks: {data.get('count')}"
            )
            
            self.print_test(
                "Response includes stocks array",
                'stocks' in data and isinstance(data['stocks'], list),
                f"Returned: {len(data.get('stocks', []))} stocks"
            )
            
            if data.get('stocks'):
                stock = data['stocks'][0]
                required_fields = ['symbol', 'securityName', 'market', 'price']
                has_fields = all(field in stock for field in required_fields)
                
                self.print_test(
                    "Stock objects have required fields",
                    has_fields,
                    f"Fields: {', '.join(required_fields)}"
                )
            
            # Test pagination
            response2 = requests.get(f"{API_BASE_URL}/stocks?limit=5&offset=5", timeout=10)
            data2 = response2.json()
            
            self.print_test(
                "Pagination works",
                response2.status_code == 200 and len(data2.get('stocks', [])) <= 5,
                f"Returned {len(data2.get('stocks', []))} stocks with limit=5"
            )
            
            # Test search
            response3 = requests.get(f"{API_BASE_URL}/stocks?search=AAB", timeout=10)
            data3 = response3.json()
            
            self.print_test(
                "Search functionality works",
                response3.status_code == 200,
                f"Found {len(data3.get('stocks', []))} stocks matching 'AAB'"
            )
            
            return response.status_code == 200
        
        except Exception as e:
            self.print_test("Stocks endpoint responds", False, str(e))
            return False
    
    def test_stock_details(self) -> bool:
        """Test stock details endpoint"""
        self.print_header("Testing Stock Details")
        
        success = True
        for symbol in TEST_SYMBOLS:
            try:
                response = requests.get(f"{API_BASE_URL}/stocks/{symbol}", timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    stock = data.get('stock', {})
                    
                    self.print_test(
                        f"Details for {symbol}",
                        data.get('success') == True,
                        f"Symbol: {stock.get('symbol')}, Price: ${stock.get('price')}"
                    )
                    
                    if stock.get('filing_count', 0) > 0:
                        self.print_info(f"Has {stock['filing_count']} SEC filings")
                    else:
                        self.print_warning(f"No SEC filings available for {symbol}")
                
                elif response.status_code == 404:
                    self.print_warning(f"Stock {symbol} not found in database")
                else:
                    self.print_test(
                        f"Details for {symbol}",
                        False,
                        f"Unexpected status: {response.status_code}"
                    )
                    success = False
                
            except Exception as e:
                self.print_test(f"Details for {symbol}", False, str(e))
                success = False
        
        return success
    
    def test_filings(self) -> bool:
        """Test SEC filings endpoint"""
        self.print_header("Testing SEC Filings")
        
        for symbol in TEST_SYMBOLS:
            try:
                response = requests.get(f"{API_BASE_URL}/stocks/{symbol}/filings", timeout=10)
                data = response.json()
                
                if response.status_code == 200:
                    filing_count = data.get('count', 0)
                    
                    if filing_count > 0:
                        self.print_test(
                            f"Filings for {symbol}",
                            True,
                            f"Found {filing_count} filings"
                        )
                        
                        filing = data['filings'][0]
                        self.print_info(f"Latest: {filing.get('form_type')} from {filing.get('filing_date')}")
                    else:
                        self.print_warning(f"No filings available for {symbol}")
                
                else:
                    self.print_test(
                        f"Filings for {symbol}",
                        False,
                        f"Status: {response.status_code}"
                    )
            
            except Exception as e:
                self.print_test(f"Filings for {symbol}", False, str(e))
        
        return True
    
    def test_debt_analysis(self) -> bool:
        """Test debt analysis endpoint"""
        self.print_header("Testing Debt Analysis")
        
        for symbol in TEST_SYMBOLS:
            try:
                response = requests.get(f"{API_BASE_URL}/stocks/{symbol}/debt", timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    debt = data.get('debt_summary', {})
                    risk = data.get('risk_assessment', {})
                    
                    self.print_test(
                        f"Debt analysis for {symbol}",
                        True,
                        f"Total debt: ${debt.get('total_debt', 0):,.0f}, Risk: {risk.get('level', 'N/A')}"
                    )
                    
                    if risk.get('score'):
                        self.print_info(f"Risk score: {risk['score']}/100")
                
                elif response.status_code == 404:
                    self.print_warning(f"No debt analysis available for {symbol} (expected - needs SEC data)")
                
                else:
                    self.print_test(
                        f"Debt analysis for {symbol}",
                        False,
                        f"Unexpected status: {response.status_code}"
                    )
            
            except Exception as e:
                self.print_test(f"Debt analysis for {symbol}", False, str(e))
        
        return True
    
    def test_stats(self) -> bool:
        """Test statistics endpoint"""
        self.print_header("Testing Statistics")
        
        try:
            response = requests.get(f"{API_BASE_URL}/stats", timeout=10)
            data = response.json()
            
            self.print_test(
                "Stats endpoint responds",
                response.status_code == 200,
                f"Status: {response.status_code}"
            )
            
            if response.status_code == 200:
                stats = data.get('stats', {})
                
                self.print_info(f"Total stocks: {stats.get('total_stocks', 0)}")
                self.print_info(f"Stocks with filings: {stats.get('stocks_with_filings', 0)}")
                self.print_info(f"Total filings: {stats.get('total_filings', 0)}")
                self.print_info(f"Stocks with debt analysis: {stats.get('stocks_with_debt_analysis', 0)}")
                
                if stats.get('total_stocks', 0) == 0:
                    self.print_warning("Database appears to be empty")
                else:
                    self.print_test(
                        "Database has stock data",
                        stats['total_stocks'] > 0,
                        f"{stats['total_stocks']} stocks found"
                    )
            
            return response.status_code == 200
        
        except Exception as e:
            self.print_test("Stats endpoint responds", False, str(e))
            return False
    
    def test_frontend(self) -> bool:
        """Test if frontend is accessible"""
        self.print_header("Testing Frontend")
        
        try:
            response = requests.get(FRONTEND_URL, timeout=5)
            
            self.print_test(
                "Frontend is accessible",
                response.status_code == 200,
                f"URL: {FRONTEND_URL}"
            )
            
            return response.status_code == 200
        
        except requests.exceptions.ConnectionError:
            self.print_test("Frontend is accessible", False, "Connection refused - Is the frontend running?")
            return False
        except Exception as e:
            self.print_test("Frontend is accessible", False, str(e))
            return False
    
    def print_summary(self):
        """Print test summary"""
        elapsed = time.time() - self.start_time
        total = self.passed + self.failed
        
        self.print_header("Test Summary")
        
        print(f"  Total tests: {total}")
        print(f"  {GREEN}Passed: {self.passed}{RESET}")
        print(f"  {RED}Failed: {self.failed}{RESET}")
        print(f"  {YELLOW}Warnings: {self.warnings}{RESET}")
        print(f"  Time: {elapsed:.2f}s")
        
        if self.failed == 0:
            print(f"\n  {GREEN}✓ All tests passed!{RESET}\n")
            return 0
        else:
            print(f"\n  {RED}✗ {self.failed} test(s) failed{RESET}\n")
            return 1
    
    def run_all_tests(self):
        """Run all tests"""
        print(f"\n{BLUE}{'='*60}")
        print(f"OTC Markets API - Comprehensive Test Suite")
        print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}{RESET}\n")
        
        # Check if API is running first
        if not self.test_health():
            print(f"\n{RED}ERROR: API server is not running!{RESET}")
            print(f"Please start it with: {YELLOW}python3 api_server.py{RESET}\n")
            return 1
        
        # Run all tests
        self.test_stocks_list()
        self.test_stock_details()
        self.test_filings()
        self.test_debt_analysis()
        self.test_stats()
        self.test_frontend()
        
        # Print summary
        return self.print_summary()


if __name__ == "__main__":
    tester = APITester()
    exit_code = tester.run_all_tests()
    sys.exit(exit_code)
