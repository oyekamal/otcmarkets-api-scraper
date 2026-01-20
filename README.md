# OTC Markets Stock Scraper

A Python scraper to fetch stock data from OTC Markets with support for multiple filters (markets, security types, countries, etc.) and multiple export formats (CSV, JSON, SQLite).

## 🚀 Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the scraper with default settings (top 20 stocks)
python3 otc_advanced_scraper.py

# Or fetch all stocks (paginated)
python3 otc_advanced_scraper.py --fetch-all

# Setup daily automation
./setup_cron.sh
```

## 📋 Features

- ✅ Fetch stocks with customizable filters
- ✅ Support for all markets (OTCQX, OTCQB, Pink, Grey Market, etc.)
- ✅ Filter by security type, country, and more
- ✅ Export to CSV, JSON, and SQLite database
- ✅ Pagination support for large datasets
- ✅ Automatic daily scheduling
- ✅ Comprehensive logging

## 🔧 Usage

### Basic Usage
```bash
# Fetch top 20 stocks
python3 otc_advanced_scraper.py

# Fetch all stocks (all pages)
python3 otc_advanced_scraper.py --fetch-all

# Fetch with specific page size
python3 otc_advanced_scraper.py --page-size 100

# Fetch multiple pages
python3 otc_advanced_scraper.py --max-pages 5
```

### Advanced Filters
```bash
# The scraper uses filters defined in config.json
# Edit config.json to customize:
# - markets: Which OTC markets to include
# - security_types: Types of securities
# - countries: Filter by country
# - caveat_emptor: Include/exclude CE stocks
```

## 📊 Output Formats

### CSV Files
`otc_stocks_YYYY-MM-DD_HHMMSS.csv`
- Spreadsheet-compatible format
- All stock fields included

### JSON Files
`otc_stocks_YYYY-MM-DD_HHMMSS.json`
- Includes metadata (timestamp, count, filters)
- Structured data format

### SQLite Database
`otc_stocks.db`
- Persistent storage with tables:
  - `stocks`: Current stock data
  - `stock_history`: Historical snapshots
  - `scrape_runs`: Scraping session metadata

## ⏰ Scheduling Daily Runs

```bash
# Run the setup script
./setup_cron.sh

# Or manually add to crontab
crontab -e
# Add: 0 18 * * * cd /home/oye/Documents/free_work/otc_market && python3 otc_advanced_scraper.py >> logs/scraper.log 2>&1
```

## 📖 API Documentation

See [API_DOCUMENTATION.md](API_DOCUMENTATION.md) for:
- Complete API endpoint details
- All available filters and parameters
- Response structure
- Example requests

## 📂 Output Files

```
otc_market/
├── otc_stocks_2026-01-20_115525.csv    # Daily CSV export
├── otc_stocks_2026-01-20_115525.json   # Daily JSON export
├── otc_stocks.db                        # SQLite database
└── logs/                                # Execution logs
```

## ⚙️ Configuration

Edit `config.json` to customize:
```json
{
  "api_endpoint": "https://www.otcmarkets.com/research/stock-screener/api",
  "filters": {
    "markets": [1, 10, 20, 30, 40, 21],
    "security_types": ["Common Stock", "ADRs", ...],
    "countries": ["USA", "Canada", ...],
    "caveat_emptor": true
  },
  "settings": {
    "page_size": 20,
    "max_pages": null,
    "timeout": 30
  }
}
```

## 📝 License

MIT License - Use and modify as needed.
