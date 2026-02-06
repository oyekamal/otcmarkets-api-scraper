# SEC Filings & Debt Analysis Implementation Plan

## 📋 Executive Summary
This document outlines the complete implementation plan for adding SEC filings analysis and debt information extraction to the OTC Markets scraper. Users will be able to see detailed financial information including convertible debt, notes due dates, and other debt obligations for any OTC stock.

---

## 🎯 Objective
Add SEC EDGAR integration to scrape and analyze financial filings (10-K, 10-Q, 8-K) for all OTC stocks, extracting key debt metrics and displaying them in the dashboard when users click on a ticker.

---

## 🏗️ Architecture Overview

### System Components
```
┌─────────────────────────────────────────────────────────────┐
│                    OTC Markets Scraper                       │
│  (Fetches: Symbol, Price, Volume, Market, Industry, etc.)   │
└─────────────────┬───────────────────────────────────────────┘
                  │
                  ├──► SQLite Database (Enhanced)
                  │    • stocks table (existing)
                  │    • sec_filings table (NEW)
                  │    • debt_analysis table (NEW)
                  │
┌─────────────────▼───────────────────────────────────────────┐
│                  SEC EDGAR Scraper (NEW)                     │
│  • Fetch CIK (Central Index Key) for each ticker            │
│  • Download recent filings (10-K, 10-Q, 8-K)               │
│  • Parse financial statements                               │
│  • Extract debt information                                 │
└─────────────────┬───────────────────────────────────────────┘
                  │
                  ├──► Debt Analyzer (NEW)
                  │    • Identifies convertible debt
                  │    • Extracts maturity dates
                  │    • Calculates debt ratios
                  │    • Flags high-risk debt situations
                  │
┌─────────────────▼───────────────────────────────────────────┐
│                  Flask API Server (NEW)                      │
│  Endpoints:                                                  │
│  • GET /api/stocks - List all stocks                        │
│  • GET /api/stocks/:symbol - Get stock details              │
│  • GET /api/stocks/:symbol/filings - Get SEC filings        │
│  • GET /api/stocks/:symbol/debt - Get debt analysis         │
└─────────────────┬───────────────────────────────────────────┘
                  │
┌─────────────────▼───────────────────────────────────────────┐
│               React Frontend (ENHANCED)                      │
│  • Stock listing table (existing, enhanced)                 │
│  • Click ticker → Opens detailed modal                      │
│  • Shows: Filings list, Debt summary, Key metrics           │
│  • Visual indicators for debt risk levels                   │
└─────────────────────────────────────────────────────────────┘
```

---

## 📦 New Files to Create

### 1. **sec_edgar_scraper.py** (NEW)
**Purpose:** Fetch and parse SEC filings from EDGAR database

**Key Functions:**
- `get_cik_from_ticker(ticker)` - Map ticker to CIK
- `fetch_company_filings(cik, form_types=['10-K', '10-Q', '8-K'])` - Get filings
- `download_filing(filing_url)` - Download HTML/XML filing
- `parse_financial_tables(filing_html)` - Extract financial data
- `extract_debt_info(filing)` - Parse debt-specific information

**Data Extracted:**
- Long-term debt
- Short-term debt / Current portion
- Convertible notes
- Maturity dates
- Interest rates
- Covenants and restrictions

---

### 2. **debt_analyzer.py** (NEW)
**Purpose:** Analyze debt data and calculate risk metrics

**Key Functions:**
- `analyze_debt_structure(debt_data)` - Categorize debt types
- `identify_near_term_obligations(debt_data)` - Find debt due soon
- `calculate_debt_ratios(debt_data, market_cap)` - Debt/equity, etc.
- `assess_risk_level(debt_analysis)` - Flag high/medium/low risk
- `generate_debt_summary(symbol)` - Create comprehensive report

**Risk Indicators:**
- Debt due within 6 months (HIGH RISK)
- Convertible debt > 50% market cap (HIGH RISK)
- Total debt > 2x revenue (MEDIUM RISK)
- No recent filings (DATA WARNING)

---

### 3. **api_server.py** (NEW)
**Purpose:** Flask REST API to serve data to frontend

**Endpoints:**
```python
GET  /api/stocks                    # List all stocks
GET  /api/stocks/:symbol            # Stock details
GET  /api/stocks/:symbol/filings    # Recent filings
GET  /api/stocks/:symbol/debt       # Debt analysis
GET  /api/stocks/:symbol/refresh    # Force refresh from SEC
POST /api/refresh-all               # Refresh all filings (admin)
```

**CORS Configuration:** Allow frontend on localhost:5173

---

### 4. **database_schema.sql** (NEW)
**Purpose:** Database schema for new tables

```sql
-- SEC Filings table
CREATE TABLE sec_filings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    symbol TEXT NOT NULL,
    cik TEXT NOT NULL,
    form_type TEXT NOT NULL,  -- '10-K', '10-Q', '8-K'
    filing_date DATE NOT NULL,
    period_end_date DATE,
    accession_number TEXT UNIQUE NOT NULL,
    filing_url TEXT,
    filing_html TEXT,  -- Cached filing content
    parsed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (symbol) REFERENCES stocks(symbol)
);

-- Debt Analysis table
CREATE TABLE debt_analysis (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    symbol TEXT NOT NULL,
    filing_id INTEGER,
    analysis_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Debt Amounts (in USD)
    total_debt REAL,
    long_term_debt REAL,
    short_term_debt REAL,
    convertible_debt REAL,
    
    -- Maturity Info
    debt_due_6months REAL,
    debt_due_1year REAL,
    debt_due_2years REAL,
    nearest_maturity_date DATE,
    
    -- Ratios and Metrics
    debt_to_equity REAL,
    debt_to_revenue REAL,
    interest_coverage REAL,
    
    -- Risk Assessment
    risk_level TEXT CHECK(risk_level IN ('LOW', 'MEDIUM', 'HIGH', 'CRITICAL')),
    risk_factors TEXT,  -- JSON array of specific risks
    
    -- Metadata
    data_quality TEXT CHECK(data_quality IN ('COMPLETE', 'PARTIAL', 'OUTDATED')),
    last_filing_date DATE,
    
    FOREIGN KEY (symbol) REFERENCES stocks(symbol),
    FOREIGN KEY (filing_id) REFERENCES sec_filings(id)
);

-- Index for fast lookups
CREATE INDEX idx_filings_symbol ON sec_filings(symbol);
CREATE INDEX idx_debt_symbol ON debt_analysis(symbol);
CREATE INDEX idx_filings_date ON sec_filings(filing_date);
```

---

## 🔄 Updated Files

### 1. **otc_advanced_scraper.py** (MODIFIED)
**Changes:**
- Add method to save CIK mapping for each stock
- Create trigger to fetch SEC data after scraping
- Add `enrich_with_sec_data()` method
- Update SQLite schema to include CIK column

---

### 2. **requirements.txt** (MODIFIED)
**New Dependencies:**
```
requests>=2.31.0
beautifulsoup4>=4.12.0      # HTML parsing
lxml>=4.9.0                  # XML parsing
python-edgar>=3.2.0          # SEC EDGAR library
flask>=3.0.0                 # API server
flask-cors>=4.0.0            # CORS support
```

---

### 3. **frontend/src/App.jsx** (ENHANCED)
**New Features:**
- Add `selectedStock` state for modal
- Add `stockDetails` state for fetched data
- Create `fetchStockDetails(symbol)` function
- Handle modal open/close

---

### 4. **frontend/src/components/StocksTable.jsx** (ENHANCED)
**Changes:**
- Make ticker symbol clickable
- Add onClick handler to trigger modal
- Style ticker as link/button

---

### 5. **frontend/src/components/StockDetailModal.jsx** (NEW)
**Purpose:** Modal to display detailed stock information

**Sections:**
- **Header:** Symbol, Company Name, Market
- **SEC Filings Tab:** List of recent 10-K, 10-Q, 8-K with links
- **Debt Analysis Tab:** 
  - Total Debt breakdown chart
  - Maturity timeline
  - Risk indicators (badges)
  - Key metrics table
- **Quick Stats:** Price, Volume, Market Cap

---

### 6. **frontend/src/services/api.js** (ENHANCED)
**New Functions:**
```javascript
export async function fetchStockDetails(symbol) { ... }
export async function fetchStockFilings(symbol) { ... }
export async function fetchDebtAnalysis(symbol) { ... }
export async function refreshStockData(symbol) { ... }
```

---

### 7. **frontend/package.json** (MODIFIED)
**New Dependencies:**
```json
{
  "dependencies": {
    "react-modal": "^3.16.1",
    "recharts": "^2.10.0",  // For debt charts
    "date-fns": "^3.0.0"    // Date formatting
  }
}
```

---

## 🗂️ Database Schema Changes

### Enhanced `stocks` table:
```sql
ALTER TABLE stocks ADD COLUMN cik TEXT;
ALTER TABLE stocks ADD COLUMN has_filings BOOLEAN DEFAULT 0;
ALTER TABLE stocks ADD COLUMN last_filing_check TIMESTAMP;
ALTER TABLE stocks ADD COLUMN debt_risk_level TEXT;
```

---

## 🔍 SEC EDGAR Data Flow

### Step 1: Ticker → CIK Mapping
```
Ticker: OZSC
↓
SEC CIK Lookup: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001460208
↓
CIK: 0001460208 (extracted from response)
```

### Step 2: Fetch Filings List
```
Request: https://data.sec.gov/submissions/CIK0001460208.json
↓
Response: {
  "filings": {
    "recent": {
      "accessionNumber": ["0001493152-22-032031", ...],
      "filingDate": ["2022-11-15", ...],
      "form": ["10-K", "10-Q", ...]
    }
  }
}
```

### Step 3: Download & Parse Filing
```
Filing URL: https://www.sec.gov/Archives/edgar/data/1460208/0001493152-22-032031/ozsc_10k.htm
↓
Parse HTML tables for:
- Balance Sheet → Liabilities section
- Notes to Financial Statements → Debt schedules
↓
Extract:
- "Convertible Notes Payable": $X,XXX,XXX
- "Maturity Date": MM/DD/YYYY
- "Interest Rate": X.X%
```

### Step 4: Analyze & Store
```
Debt Analyzer:
- Total Debt: $5,500,000
- Convertible: $3,200,000
- Due in 6mo: $1,100,000
- Risk: HIGH (debt due soon)
↓
Store in debt_analysis table
```

---

## 🎨 Frontend UI Components

### Stock Detail Modal Layout:
```
┌────────────────────────────────────────────────────────┐
│  [X] Close                                             │
│  ┌──────────────────────────────────────────────────┐ │
│  │  OZSC - Ozop Surgical Corp                       │ │
│  │  Market: Pink  •  Price: $0.0045  •  Vol: 2.5M   │ │
│  └──────────────────────────────────────────────────┘ │
│                                                        │
│  [ SEC Filings ]  [ Debt Analysis ]  [ Quick Stats ]  │
│                                                        │
│  ┌─ Debt Analysis Tab ──────────────────────────────┐ │
│  │                                                   │ │
│  │  Risk Level: 🔴 HIGH                             │ │
│  │  Reason: $1.1M convertible debt due in 3 months  │ │
│  │                                                   │ │
│  │  Total Debt: $5,500,000                          │ │
│  │  ├─ Long-term: $2,300,000                        │ │
│  │  ├─ Short-term: $1,000,000                       │ │
│  │  └─ Convertible: $3,200,000                      │ │
│  │                                                   │ │
│  │  Maturity Timeline:                              │ │
│  │  ├─ Mar 2026: $1,100,000 (Convertible)          │ │
│  │  ├─ Sep 2026: $900,000 (Bank loan)              │ │
│  │  └─ Dec 2027: $1,500,000 (Convertible)          │ │
│  │                                                   │ │
│  │  Debt Ratios:                                    │ │
│  │  • Debt/Equity: 3.2x                             │ │
│  │  • Debt/Market Cap: 125%                         │ │
│  │                                                   │ │
│  │  Last Filing: 10-K (Nov 15, 2022)               │ │
│  │  [View Full Filing →]                            │ │
│  └──────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────┘
```

---

## ⚙️ Implementation Phases

### **Phase 1: Backend Core** (Est. 4-6 hours)
1. Create `sec_edgar_scraper.py`
2. Implement CIK lookup
3. Implement filing fetcher
4. Test with 5-10 sample tickers

### **Phase 2: Debt Parser** (Est. 3-4 hours)
1. Create `debt_analyzer.py`
2. Implement HTML table parser
3. Extract debt amounts and dates
4. Test parsing accuracy

### **Phase 3: Database** (Est. 2-3 hours)
1. Create new tables (sec_filings, debt_analysis)
2. Update otc_advanced_scraper.py
3. Add integration hooks
4. Test data storage

### **Phase 4: API Server** (Est. 3-4 hours)
1. Create `api_server.py`
2. Implement endpoints
3. Add error handling
4. Test API responses

### **Phase 5: Frontend Integration** (Est. 4-5 hours)
1. Create StockDetailModal component
2. Update StocksTable (clickable tickers)
3. Add API service functions
4. Style modal and tabs

### **Phase 6: Testing & Refinement** (Est. 2-3 hours)
1. End-to-end testing
2. Handle edge cases (no filings, parsing errors)
3. Performance optimization
4. Documentation

**Total Estimated Time: 18-25 hours**

---

## 🚀 Deployment Steps

### 1. Update Backend
```bash
pip install -r requirements.txt
python3 sec_edgar_scraper.py --test  # Test scraper
python3 api_server.py  # Start API on port 5000
```

### 2. Update Frontend
```bash
cd frontend
npm install
npm run dev  # Start dev server on port 5173
```

### 3. Initial Data Load
```bash
# Scrape OTC stocks (existing)
python3 otc_advanced_scraper.py --fetch-all

# Enrich with SEC data (new)
python3 sec_edgar_scraper.py --enrich-all --limit 100
```

---

## 📊 Example Output

### API Response: `/api/stocks/OZSC/debt`
```json
{
  "symbol": "OZSC",
  "company_name": "Ozop Surgical Corp",
  "analysis_date": "2026-02-06T21:30:00Z",
  "debt_summary": {
    "total_debt": 5500000,
    "long_term_debt": 2300000,
    "short_term_debt": 1000000,
    "convertible_debt": 3200000
  },
  "maturity_schedule": [
    {
      "date": "2026-03-15",
      "amount": 1100000,
      "type": "Convertible Notes",
      "days_until_due": 37
    },
    {
      "date": "2026-09-30",
      "amount": 900000,
      "type": "Bank Loan",
      "days_until_due": 235
    }
  ],
  "ratios": {
    "debt_to_equity": 3.2,
    "debt_to_market_cap": 1.25,
    "current_ratio": 0.45
  },
  "risk_assessment": {
    "level": "HIGH",
    "score": 78,
    "factors": [
      "Convertible debt due within 90 days",
      "Debt exceeds market capitalization",
      "Low current ratio indicates liquidity issues"
    ]
  },
  "last_filing": {
    "form_type": "10-K",
    "filing_date": "2022-11-15",
    "period_end": "2022-09-30",
    "url": "https://www.sec.gov/cgi-bin/viewer?action=view&cik=1460208&accession_number=0001493152-22-032031"
  }
}
```

---

## 🛡️ Error Handling

### Common Scenarios:
1. **No CIK Found:** Display "SEC data unavailable for this ticker"
2. **No Recent Filings:** Show last known filing date, mark as OUTDATED
3. **Parsing Failures:** Store raw filing, mark for manual review
4. **API Rate Limits:** Implement exponential backoff, queue system
5. **Network Errors:** Retry 3 times, then mark as failed

---

## 🔐 Security & Compliance

### SEC EDGAR API Guidelines:
- **User-Agent Required:** Must identify your app
- **Rate Limit:** 10 requests/second maximum
- **Fair Use:** Don't overwhelm the system
- **Attribution:** Link back to SEC source

### Implementation:
```python
headers = {
    'User-Agent': 'OTC Markets Viewer support@yourcompany.com',
    'Accept-Encoding': 'gzip, deflate',
    'Host': 'www.sec.gov'
}
```

---

## 📈 Future Enhancements

1. **Automated Alerts:** Email when debt due dates approach
2. **Historical Trends:** Track debt levels over time (charts)
3. **Peer Comparison:** Compare debt ratios to industry averages
4. **XBRL Parsing:** More accurate data from structured filings
5. **AI Summarization:** Use GPT to summarize filing notes
6. **Insider Trading:** Add Section 16 filings (insider transactions)

---

## ✅ Success Criteria

- [ ] SEC data fetched for 95%+ of OTC tickers
- [ ] Debt parsing accuracy > 90%
- [ ] Modal loads in < 2 seconds
- [ ] No crashes on edge cases
- [ ] Clean, professional UI
- [ ] Mobile responsive design
- [ ] Comprehensive error messages

---

## 📚 Resources

- **SEC EDGAR API:** https://www.sec.gov/edgar/sec-api-documentation
- **CIK Lookup:** https://www.sec.gov/cgi-bin/browse-edgar
- **Filing Search:** https://www.sec.gov/edgar/search/
- **Python EDGAR Library:** https://github.com/sec-edgar/sec-edgar
- **Sample Filing:** https://www.sec.gov/cgi-bin/viewer?action=view&cik=1460208&accession_number=0001493152-22-032031

---

## 🎯 Next Steps

1. **Review this plan** - Confirm approach and scope
2. **Start Phase 1** - Build SEC scraper core
3. **Iterate quickly** - Test with real data early
4. **Get feedback** - Show client preview after Phase 4

**Ready to begin implementation?** Let's build this! 🚀
