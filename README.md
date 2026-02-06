# OTC Markets Stock Scraper with SEC Filings & Debt Analysis

A comprehensive Python scraper and React dashboard to fetch OTC stock data with **integrated SEC filings analysis and debt tracking**. View convertible debt, maturity dates, and risk assessments for any OTC stock with a single click!

## 🌟 New Features

### 🔥 SEC Filings Integration
- **Automatic SEC data fetching** from official EDGAR API
- **Debt analysis** with risk assessment (LOW, MEDIUM, HIGH, CRITICAL)
- **Maturity tracking** - See when debt is due
- **Interactive modal** - Click any ticker to view detailed debt information
- **No web scraping** - Uses official SEC APIs (legal & reliable)

### 💡 Smart Debt Detection
- Identifies convertible notes and maturity dates
- Calculates debt-to-market-cap ratios
- Flags high-risk debt situations
- Links directly to original SEC filings

## 🚀 Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Scrape OTC stocks and enrich with SEC data
python3 otc_advanced_scraper.py --enrich-sec --limit 10

# Analyze debt
python3 debt_analyzer.py --all

# Start API server
python3 api_server.py

# In new terminal: Start frontend
cd frontend && npm install && npm run dev

# Open http://localhost:3000 and click any ticker!
```

## 📖 Documentation

- **[IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md)** - Complete technical architecture
- **[DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)** - Step-by-step setup guide
- **[SUMMARY.md](SUMMARY.md)** - Feature overview and quick reference
- **[API_DOCUMENTATION.md](API_DOCUMENTATION.md)** - OTC Markets API reference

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
