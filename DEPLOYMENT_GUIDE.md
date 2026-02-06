# SEC Filings & Debt Analysis - Deployment Guide

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- pip and npm installed

### Backend Setup

1. **Install Python dependencies:**
```bash
pip install -r requirements.txt
```

2. **Test SEC scraper:**
```bash
# Test with a sample ticker
python3 sec_edgar_scraper.py --test --ticker AAPL
```

3. **Scrape OTC stocks (this will take time):**
```bash
# Fetch OTC stocks from OTC Markets
python3 otc_advanced_scraper.py

# OR enrich with SEC data immediately
python3 otc_advanced_scraper.py --enrich-sec --limit 50
```

4. **Enrich existing stocks with SEC data:**
```bash
# Enrich 10 stocks (for testing)
python3 sec_edgar_scraper.py --enrich-all --limit 10

# Enrich more stocks (will take longer)
python3 sec_edgar_scraper.py --enrich-all --limit 100
```

5. **Analyze debt:**
```bash
# Analyze all stocks with filings
python3 debt_analyzer.py --all

# Or analyze specific stock
python3 debt_analyzer.py --ticker OZSC
```

6. **Start the API server:**
```bash
python3 api_server.py
```
API will run on **http://localhost:5000**

### Frontend Setup

1. **Navigate to frontend directory:**
```bash
cd frontend
```

2. **Install dependencies:**
```bash
npm install
```

3. **Start development server:**
```bash
npm run dev
```
Frontend will run on **http://localhost:3000**

---

## 📊 How It Works

### Data Flow:

```
1. OTC Markets API
   ↓
   [otc_advanced_scraper.py]
   ↓
   SQLite: stocks table

2. SEC EDGAR API
   ↓
   [sec_edgar_scraper.py]
   ↓
   SQLite: sec_filings table

3. Debt Extraction
   ↓
   [debt_analyzer.py]
   ↓
   SQLite: debt_analysis table

4. Flask API
   ↓
   [api_server.py]
   ↓
   React Frontend
```

---

## 🗄️ Database Structure

After running scrapers, you'll have **otc_stocks.db** with these tables:

- **stocks**: OTC stock data (symbol, price, volume, market, etc.)
- **sec_filings**: SEC filings (10-K, 10-Q, 8-K) with HTML content
- **debt_analysis**: Parsed debt information with risk assessment

---

## 🌐 API Endpoints

### Health Check
```bash
curl http://localhost:5000/api/health
```

### Get All Stocks
```bash
curl http://localhost:5000/api/stocks?limit=20
```

### Get Stock Details
```bash
curl http://localhost:5000/api/stocks/OZSC
```

### Get SEC Filings
```bash
curl http://localhost:5000/api/stocks/OZSC/filings
```

### Get Debt Analysis
```bash
curl http://localhost:5000/api/stocks/OZSC/debt
```

### Refresh Stock Data (POST)
```bash
curl -X POST http://localhost:5000/api/stocks/OZSC/refresh
```

### Get Statistics
```bash
curl http://localhost:5000/api/stats
```

---

## 📱 Frontend Usage

1. Open browser to **http://localhost:3000**
2. Browse OTC stocks in the table
3. **Click any ticker symbol** to open detailed modal
4. View three tabs:
   - **Debt Analysis**: Debt summary, risk level, maturity timeline
   - **SEC Filings**: Recent 10-K, 10-Q, 8-K with links
   - **Quick Stats**: Price, volume, performance metrics

---

## ⚙️ Configuration

### Backend Config
No changes needed! Uses default settings.

### Frontend Config
Create `.env` file in `frontend/` directory (optional):
```env
VITE_BACKEND_URL=http://localhost:5000/api
```

---

## 🔄 Regular Updates

### Daily Stock Updates:
```bash
# Add to crontab for daily updates at 6 PM
0 18 * * * cd /path/to/project && python3 otc_advanced_scraper.py >> logs/scraper.log 2>&1
```

### Weekly SEC Updates:
```bash
# Update SEC data weekly on Sundays at 2 AM
0 2 * * 0 cd /path/to/project && python3 sec_edgar_scraper.py --enrich-all --limit 500 >> logs/sec.log 2>&1
```

---

## 🐛 Troubleshooting

### Problem: "No CIK found for ticker"
**Solution:** Not all OTC stocks have SEC filings. This is normal for many Pink Sheet stocks.

### Problem: "Rate limit exceeded"
**Solution:** SEC limits to 10 requests/second. The scraper automatically handles this, but if you see errors, increase the delay in `sec_edgar_scraper.py`:
```python
self.rate_limit_delay = 0.15  # Increase from 0.11 to 0.15
```

### Problem: "Failed to parse debt"
**Solution:** Some filings have non-standard formats. The parser extracts what it can. Check `data_quality` field in response.

### Problem: Frontend can't connect to backend
**Solution:** 
1. Make sure API server is running: `python3 api_server.py`
2. Check console for CORS errors
3. Verify backend URL in frontend/src/services/api.js

### Problem: Modal shows "No debt analysis available"
**Solution:**
1. Check if stock has SEC filings: `curl http://localhost:5000/api/stocks/SYMBOL/filings`
2. Run debt analyzer: `python3 debt_analyzer.py --ticker SYMBOL`
3. Click "Fetch SEC Data" button in modal

---

## 📈 Performance Notes

- **Initial scrape**: 1-2 minutes for 100 stocks
- **SEC enrichment**: ~10-15 seconds per stock (due to rate limiting)
- **Debt analysis**: ~1 second per stock
- **API response**: < 200ms per request

For **1000 stocks with full SEC data**, expect:
- Initial scrape: 10-20 minutes
- SEC enrichment: 2-3 hours
- Database size: 50-100 MB

---

## 🔐 Security Notes

### SEC EDGAR API Requirements:
- User-Agent must be set (already configured)
- Rate limit: 10 requests/second max (handled automatically)
- No authentication required

### API Server:
- Currently runs without authentication
- For production, add API keys or OAuth
- CORS enabled for localhost (change for production)

---

## 📚 Example Workflow

### Scenario: Add debt analysis for 100 stocks

```bash
# Step 1: Scrape OTC stocks
python3 otc_advanced_scraper.py

# Step 2: Enrich with SEC data (will take ~15-20 minutes)
python3 sec_edgar_scraper.py --enrich-all --limit 100

# Step 3: Analyze debt
python3 debt_analyzer.py --all

# Step 4: Start API
python3 api_server.py

# Step 5: In another terminal, start frontend
cd frontend && npm run dev

# Step 6: Open http://localhost:3000 and click any ticker
```

---

## 🎯 Next Steps

### For Development:
- Add more debt metrics (debt-to-revenue, interest coverage)
- Implement XBRL parsing for more accurate data
- Add charts for debt trends over time
- Create email alerts for debt maturity

### For Production:
- Deploy API to cloud (Heroku, AWS, DigitalOcean)
- Deploy frontend to Vercel/Netlify
- Add database backups
- Implement caching (Redis)
- Add authentication

---

## 📞 Support

If you encounter issues:
1. Check the logs in console
2. Review the IMPLEMENTATION_PLAN.md for architecture details
3. Test individual components separately

---

## ✅ Verification Checklist

- [ ] Backend dependencies installed (`pip install -r requirements.txt`)
- [ ] Database created (run `python3 otc_advanced_scraper.py`)
- [ ] SEC data enriched (run `python3 sec_edgar_scraper.py --enrich-all --limit 10`)
- [ ] Debt analyzed (run `python3 debt_analyzer.py --all`)
- [ ] API server running (`python3 api_server.py`)
- [ ] Frontend dependencies installed (`cd frontend && npm install`)
- [ ] Frontend running (`npm run dev`)
- [ ] Can click ticker and see modal
- [ ] Debt analysis displays correctly

**All done! 🎉**
