# OTC Markets Stock Screener API Documentation

## 📡 API Overview

**Base URL**: `https://www.otcmarkets.com/research/stock-screener/api`  
**Method**: GET  
**Response Format**: JSON  
**Authentication**: None required  

## 🔑 API Parameters

### Required Parameters
None - all parameters are optional

### Optional Parameters

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `pageSize` | Integer | Number of results per page (max: 100) | `pageSize=100` |
| `page` | Integer | Page number (starts at 1) | `page=2` |
| `market` | String | Comma-separated market IDs | `market=1,10,20` |
| `securityType` | String | Comma-separated security types | `securityType=Common Stock,ADRs` |
| `country` | String | Comma-separated country names | `country=USA,Canada` |
| `ce` | Boolean | Caveat Emptor flag | `ce=true` |
| `industry` | String | Comma-separated industry IDs | `industry=123,456` |

## 🏢 Market Codes

| Code | Market Name | Description |
|------|-------------|-------------|
| `1` | OTCQX | Premium tier for established companies |
| `10` | OTCQB | Venture tier for early-stage companies |
| `20` | Pink | Open market with varying reporting standards |
| `21` | OTCID | Securities with limited quotation information |
| `30` | Grey Market | Securities with no market maker quotations |
| `40` | Expert Market | Securities restricted to expert investors |

## 📊 Security Types

Available security types (use exact names):

- `Common Stock`
- `Preferred Stock`
- `ADRs` (American Depositary Receipts)
- `Foreign Ordinary Shares`
- `Warrants`
- `Units`
- `Rights`
- `ETFs` (Exchange-Traded Funds)
- `Fund`
- `Structured Product`
- `New York Registry Shs`
- `Other Security Type`

## 🌍 Countries

Supported countries include (partial list):

**North America**: USA, Canada  
**South America**: Argentina, Bolivia, Brazil, Chile, Colombia, Costa Rica  
**Europe**: Austria, Belgium, Bulgaria, Cyprus, Czech Republic, Denmark, Finland, United Kingdom  
**Asia**: China  
**Oceania**: Australia  
**Caribbean**: Bahamas, Barbados, Bermuda, British Virgin Islands, Cayman Islands  
**Other**: Armenia, Belarus, Belize, Dominican Republic, Egypt, El Salvador, Eritrea, Faeroe Islands, United Republic of Tanzania

## 📝 Response Format

```json
{
  "count": 634,
  "pages": 7,
  "stocks": "[{\"symbol\":\"AAPL\",\"name\":\"Apple Inc.\",\"market\":\"OTCQX\",\"price\":150.25,\"volume\":1000000,...}]"
}
```

**Note**: The `stocks` field may be a JSON string that needs to be parsed again.

### Response Fields

| Field | Type | Description |
|-------|------|-------------|
| `count` | Integer | Total number of securities matching criteria |
| `pages` | Integer | Total number of pages available |
| `stocks` | String/Array | Stock data (may be JSON string) |

### Stock Object Fields

Each stock object contains (fields may vary):

| Field | Description |
|-------|-------------|
| `symbol` | Stock ticker symbol |
| `name` | Company name |
| `market` | Market name (OTCQX, OTCQB, Pink, etc.) |
| `securityType` | Type of security |
| `price` | Current/last price |
| `volume` | Trading volume |
| `country` | Country of incorporation |
| `state` | State (for US companies) |
| `industry` | Industry classification |
| `caveatEmptor` | Caveat Emptor flag |
| `tierCode` | Market tier code |
| `tierName` | Market tier name |

## 🔗 Example API Calls

### 1. Basic - Get First 20 Stocks from OTCQX
```
GET https://www.otcmarkets.com/research/stock-screener/api?market=1&pageSize=20
```

### 2. All Markets - 100 Results
```
GET https://www.otcmarkets.com/research/stock-screener/api?market=1,10,20,30,40,21&pageSize=100
```

### 3. US Common Stocks Only
```
GET https://www.otcmarkets.com/research/stock-screener/api?securityType=Common Stock&country=USA&pageSize=50
```

### 4. ADRs from All Markets
```
GET https://www.otcmarkets.com/research/stock-screener/api?securityType=ADRs&market=1,10,20,30,40,21&pageSize=100
```

### 5. Caveat Emptor Securities
```
GET https://www.otcmarkets.com/research/stock-screener/api?ce=true&pageSize=20
```

### 6. Multiple Security Types and Countries
```
GET https://www.otcmarkets.com/research/stock-screener/api?securityType=Common Stock,Preferred Stock,ADRs&country=USA,Canada,United Kingdom&market=1,10,20&pageSize=100
```

### 7. All Filters Combined
```
GET https://www.otcmarkets.com/research/stock-screener/api?securityType=Common Stock,ADRs,Foreign Ordinary Shares&market=1,10,20,30,40,21&country=USA,Canada,Australia,United Kingdom&pageSize=100&page=1
```

## 🔧 Python Usage Examples

### Simple Fetch
```python
import requests

url = "https://www.otcmarkets.com/research/stock-screener/api"
params = {
    'market': '1,10,20',
    'pageSize': 20
}

response = requests.get(url, params=params)
data = response.json()

# Parse stocks (may be double-encoded)
import json
stocks = json.loads(data['stocks']) if isinstance(data['stocks'], str) else data['stocks']

for stock in stocks:
    print(f"{stock['symbol']}: {stock['name']}")
```

### Fetch All Pages
```python
import requests
import json
import time

def fetch_all_otc_stocks(markets=[1, 10, 20]):
    base_url = "https://www.otcmarkets.com/research/stock-screener/api"
    all_stocks = []
    page = 1
    
    while True:
        params = {
            'market': ','.join(map(str, markets)),
            'pageSize': 100,
            'page': page
        }
        
        response = requests.get(base_url, params=params)
        data = response.json()
        
        stocks = json.loads(data['stocks']) if isinstance(data['stocks'], str) else data['stocks']
        
        if not stocks:
            break
        
        all_stocks.extend(stocks)
        
        if page >= data['pages']:
            break
        
        page += 1
        time.sleep(0.5)  # Rate limiting
    
    return all_stocks
```

### Filter by Multiple Criteria
```python
import requests
import json

url = "https://www.otcmarkets.com/research/stock-screener/api"

params = {
    'market': '1,10,20',  # OTCQX, OTCQB, Pink
    'securityType': 'Common Stock,ADRs',
    'country': 'USA,Canada',
    'pageSize': 100
}

response = requests.get(url, params=params)
data = response.json()

stocks = json.loads(data['stocks']) if isinstance(data['stocks'], str) else data['stocks']

print(f"Total stocks: {data['count']}")
print(f"Pages: {data['pages']}")
print(f"Fetched: {len(stocks)}")
```

## 📊 cURL Examples

### Basic Request
```bash
curl "https://www.otcmarkets.com/research/stock-screener/api?market=1&pageSize=20"
```

### With Headers
```bash
curl -H "User-Agent: Mozilla/5.0" \
     -H "Accept: application/json" \
     -H "Referer: https://www.otcmarkets.com/research/stock-screener" \
     "https://www.otcmarkets.com/research/stock-screener/api?market=1,10,20&pageSize=100"
```

### All Filters
```bash
curl -G "https://www.otcmarkets.com/research/stock-screener/api" \
     --data-urlencode "securityType=Common Stock,ADRs" \
     --data-urlencode "market=1,10,20,30,40,21" \
     --data-urlencode "country=USA,Canada" \
     --data-urlencode "pageSize=100"
```

## 🚦 Rate Limiting

- No official rate limit documented
- Recommended: Add 0.5-1 second delay between requests
- Be respectful of their servers

## ⚠️ Important Notes

1. **Double-Encoded JSON**: The `stocks` field may be a JSON string within the JSON response. Parse it twice:
   ```python
   stocks = json.loads(data['stocks'])
   ```

2. **Pagination**: Use `page` and `pages` fields to fetch all results
   - First request returns total `pages`
   - Loop through pages 1 to `pages`

3. **URL Encoding**: Use proper URL encoding for spaces in parameters:
   - `Common Stock` → `Common%20Stock`
   - Or use `requests` library which handles this automatically

4. **Case Sensitivity**: Parameter values are case-sensitive
   - Correct: `Common Stock`
   - Incorrect: `common stock`

5. **Empty Results**: If no stocks match, `stocks` will be an empty array `[]`

## 📈 Data Freshness

- Data is updated in real-time during market hours
- Historical data may be available
- Best practice: Fetch during or after market hours

## 🔍 Industry Codes

Industry codes are numeric IDs. Examples:
- Technology: `TBD`
- Healthcare: `TBD`
- Financial: `TBD`

**Note**: Industry code list to be added when provided.

## 📞 Support & Legal

- **Website**: https://www.otcmarkets.com/
- **Terms of Service**: Check OTC Markets website
- **Data Usage**: Respect their ToS and robots.txt
- **Commercial Use**: May require permission

## 🛠️ Tools Included in This Project

1. **otc_advanced_scraper.py** - Full-featured scraper with all filters
2. **otc_scraper.py** - Simple scraper
3. **test_api.py** - Interactive API tester
4. **config.json** - Configuration with all parameters documented

## 📝 Change Log

- **2026-01-20**: Initial API documentation
  - Discovered working endpoint
  - Documented all parameters
  - Added examples and usage patterns
