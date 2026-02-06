#!/usr/bin/env python3
"""
Flask API Server for OTC Markets Viewer
Provides REST endpoints for stock data, SEC filings, and debt analysis
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
import sqlite3
import requests
from typing import Dict
import logging
from datetime import datetime

# Import our modules
from sec_edgar_scraper import SECEdgarScraper
from debt_analyzer import DebtAnalyzer

# Setup
app = Flask(__name__)
CORS(app)  # Enable CORS for frontend

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DB_FILE = "otc_stocks.db"


# Helper functions
def get_db_connection():
    """Get database connection with row factory"""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def dict_from_row(row) -> Dict:
    """Convert SQLite row to dictionary"""
    return {key: row[key] for key in row.keys()}


# API Endpoints

@app.route('/api/stocks', methods=['GET'])
def get_stocks():
    """
    Get list of stocks with optional filters
    
    Query params:
        - market: Filter by market (e.g., 'OTCQX')
        - limit: Limit results (default: 100)
        - offset: Offset for pagination (default: 0)
        - search: Search by symbol or company name
    """
    try:
        market = request.args.get('market')
        limit = int(request.args.get('limit', 100))
        offset = int(request.args.get('offset', 0))
        search = request.args.get('search', '').strip()
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Build query
        query = 'SELECT * FROM stocks WHERE 1=1'
        params = []
        
        if market:
            query += ' AND market = ?'
            params.append(market)
        
        if search:
            query += ' AND (symbol LIKE ? OR securityName LIKE ?)'
            params.extend([f'%{search}%', f'%{search}%'])
        
        query += ' ORDER BY symbol LIMIT ? OFFSET ?'
        params.extend([limit, offset])
        
        cursor.execute(query, params)
        stocks = [dict_from_row(row) for row in cursor.fetchall()]
        
        # Get total count
        count_query = 'SELECT COUNT(*) as count FROM stocks WHERE 1=1'
        count_params = []
        
        if market:
            count_query += ' AND market = ?'
            count_params.append(market)
        
        if search:
            count_query += ' AND (symbol LIKE ? OR securityName LIKE ?)'
            count_params.extend([f'%{search}%', f'%{search}%'])
        
        cursor.execute(count_query, count_params)
        total = cursor.fetchone()['count']
        
        conn.close()
        
        return jsonify({
            'success': True,
            'count': total,
            'limit': limit,
            'offset': offset,
            'stocks': stocks
        })
    
    except Exception as e:
        logger.error(f"Error getting stocks: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/stocks/<symbol>', methods=['GET'])
def get_stock_details(symbol: str):
    """Get detailed information for a specific stock"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM stocks WHERE symbol = ? LIMIT 1', (symbol.upper(),))
        stock = cursor.fetchone()
        
        # If not found in database, try to fetch from OTC Markets API
        if not stock:
            logger.info(f"Stock {symbol.upper()} not in database, fetching from OTC Markets API...")
            
            try:
                import requests
                
                # Try OTC Markets API with simple search
                api_url = "https://www.otcmarkets.com/research/stock-screener/api/search"
                
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                    'Accept': 'application/json'
                }
                
                # Simple POST request with symbol filter
                payload = {
                    "page": 1,
                    "pageSize": 1,
                    "filters": {
                        "symbol": symbol.upper()
                    }
                }
                
                response = requests.post(api_url, json=payload, headers=headers, timeout=15)
                
                if response.status_code == 200:
                    data = response.json()
                    records = data.get('records', [])
                    
                    if records and len(records) > 0:
                        stock_info = records[0]
                        
                        # Insert into database
                        cursor.execute('''
                            INSERT INTO stocks (
                                symbol, securityName, market, tierCode, 
                                price, priceChange, percentChange, volume
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        ''', (
                            stock_info.get('symbol', symbol.upper()),
                            stock_info.get('securityName', 'Unknown'),
                            stock_info.get('market', 'OTC'),
                            stock_info.get('tierCode'),
                            stock_info.get('price', 0.0),
                            stock_info.get('priceChange', 0.0),
                            stock_info.get('percentChange', 0.0),
                            stock_info.get('volume', 0)
                        ))
                        
                        conn.commit()
                        logger.info(f"Successfully added {symbol.upper()} to database from OTC Markets API")
                        
                        # Fetch the newly inserted stock
                        cursor.execute('SELECT * FROM stocks WHERE symbol = ? LIMIT 1', (symbol.upper(),))
                        stock = cursor.fetchone()
                    else:
                        conn.close()
                        return jsonify({
                            'success': False, 
                            'error': f'Stock {symbol.upper()} not found in OTC Markets database. This may be a non-OTC stock (NYSE/NASDAQ).'
                        }), 404
                else:
                    logger.warning(f"OTC Markets API returned status {response.status_code}")
                    conn.close()
                    return jsonify({
                        'success': False, 
                        'error': f'Stock {symbol.upper()} not in local database. Unable to verify if it exists in OTC Markets (API returned {response.status_code}).'
                    }), 404
                    
            except requests.exceptions.Timeout:
                logger.error(f"Timeout fetching {symbol.upper()} from OTC Markets API")
                conn.close()
                return jsonify({
                    'success': False, 
                    'error': f'Stock {symbol.upper()} not in local database. OTC Markets API timeout - please try again.'
                }), 404
                
            except Exception as fetch_error:
                logger.error(f"Error fetching from OTC Markets API: {fetch_error}")
                conn.close()
                return jsonify({
                    'success': False, 
                    'error': f'Stock {symbol.upper()} not in local database. Unable to fetch from OTC Markets API.'
                }), 404
        
        stock_data = dict_from_row(stock)
        
        # Get filing count
        cursor.execute('SELECT COUNT(*) as count FROM sec_filings WHERE symbol = ?', (symbol.upper(),))
        filing_count = cursor.fetchone()['count']
        stock_data['filing_count'] = filing_count
        
        # Get latest debt analysis
        cursor.execute('''
            SELECT risk_level, total_debt FROM debt_analysis 
            WHERE symbol = ? ORDER BY analysis_date DESC LIMIT 1
        ''', (symbol.upper(),))
        
        debt = cursor.fetchone()
        if debt:
            stock_data['debt_risk_level'] = debt['risk_level']
            stock_data['total_debt'] = debt['total_debt']
        
        conn.close()
        
        return jsonify({
            'success': True,
            'stock': stock_data
        })
    
    except Exception as e:
        logger.error(f"Error getting stock details: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/stocks/<symbol>/filings', methods=['GET'])
def get_stock_filings(symbol: str):
    """Get SEC filings for a stock"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, form_type, filing_date, period_end_date, accession_number, filing_url
            FROM sec_filings 
            WHERE symbol = ? 
            ORDER BY filing_date DESC
            LIMIT 20
        ''', (symbol.upper(),))
        
        filings = [dict_from_row(row) for row in cursor.fetchall()]
        conn.close()
        
        return jsonify({
            'success': True,
            'symbol': symbol.upper(),
            'count': len(filings),
            'filings': filings
        })
    
    except Exception as e:
        logger.error(f"Error getting filings: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/stocks/<symbol>/debt', methods=['GET'])
def get_stock_debt(symbol: str):
    """Get debt analysis for a stock"""
    try:
        analyzer = DebtAnalyzer(DB_FILE)
        debt_summary = analyzer.get_debt_summary(symbol.upper())
        
        if not debt_summary:
            return jsonify({
                'success': False,
                'error': 'No debt analysis available for this stock'
            }), 404
        
        # Format response
        response = {
            'success': True,
            'symbol': symbol.upper(),
            'analysis_date': debt_summary.get('analysis_date'),
            'debt_summary': {
                'total_debt': debt_summary.get('total_debt', 0),
                'long_term_debt': debt_summary.get('long_term_debt', 0),
                'short_term_debt': debt_summary.get('short_term_debt', 0),
                'convertible_debt': debt_summary.get('convertible_debt', 0)
            },
            'maturity_schedule': {
                'debt_due_6months': debt_summary.get('debt_due_6months', 0),
                'debt_due_1year': debt_summary.get('debt_due_1year', 0),
                'debt_due_2years': debt_summary.get('debt_due_2years', 0),
                'nearest_maturity_date': debt_summary.get('nearest_maturity_date'),
                'days_until_maturity': debt_summary.get('days_until_maturity')
            },
            'ratios': {
                'debt_to_equity': debt_summary.get('debt_to_equity'),
                'debt_to_revenue': debt_summary.get('debt_to_revenue'),
                'interest_coverage': debt_summary.get('interest_coverage')
            },
            'risk_assessment': {
                'level': debt_summary.get('risk_level'),
                'score': debt_summary.get('risk_score'),
                'factors': debt_summary.get('risk_factors', [])
            },
            'metadata': {
                'data_quality': debt_summary.get('data_quality'),
                'last_filing_date': debt_summary.get('filing_date'),
                'form_type': debt_summary.get('form_type'),
                'filing_url': debt_summary.get('filing_url')
            }
        }
        
        return jsonify(response)
    
    except Exception as e:
        logger.error(f"Error getting debt analysis: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/stocks/<symbol>/refresh', methods=['POST'])
def refresh_stock_data(symbol: str):
    """Force refresh SEC data for a stock"""
    try:
        scraper = SECEdgarScraper(DB_FILE)
        analyzer = DebtAnalyzer(DB_FILE)
        
        # Fetch latest SEC data
        success = scraper.enrich_stock_with_sec_data(symbol.upper())
        
        if not success:
            return jsonify({
                'success': False,
                'error': 'Failed to fetch SEC data'
            }), 500
        
        # Analyze debt
        analyzer.analyze_stock_debt(symbol.upper())
        
        return jsonify({
            'success': True,
            'message': f'Successfully refreshed data for {symbol.upper()}'
        })
    
    except Exception as e:
        logger.error(f"Error refreshing stock data: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get overall statistics"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Total stocks
        cursor.execute('SELECT COUNT(*) as count FROM stocks')
        total_stocks = cursor.fetchone()['count']
        
        # Stocks with filings
        cursor.execute('SELECT COUNT(DISTINCT symbol) as count FROM sec_filings')
        stocks_with_filings = cursor.fetchone()['count']
        
        # Total filings
        cursor.execute('SELECT COUNT(*) as count FROM sec_filings')
        total_filings = cursor.fetchone()['count']
        
        # Stocks with debt analysis
        cursor.execute('SELECT COUNT(DISTINCT symbol) as count FROM debt_analysis')
        stocks_with_analysis = cursor.fetchone()['count']
        
        # Risk level breakdown
        cursor.execute('''
            SELECT risk_level, COUNT(*) as count 
            FROM (
                SELECT symbol, risk_level 
                FROM debt_analysis 
                WHERE id IN (
                    SELECT MAX(id) FROM debt_analysis GROUP BY symbol
                )
            )
            GROUP BY risk_level
        ''')
        
        risk_breakdown = {row['risk_level']: row['count'] for row in cursor.fetchall()}
        
        conn.close()
        
        return jsonify({
            'success': True,
            'stats': {
                'total_stocks': total_stocks,
                'stocks_with_filings': stocks_with_filings,
                'total_filings': total_filings,
                'stocks_with_debt_analysis': stocks_with_analysis,
                'risk_breakdown': risk_breakdown
            }
        })
    
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'success': True,
        'status': 'healthy',
        'timestamp': datetime.now().isoformat()
    })


# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'success': False, 'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({'success': False, 'error': 'Internal server error'}), 500


# Main
if __name__ == '__main__':
    print("\n" + "="*60)
    print("OTC Markets API Server")
    print("="*60)
    print("\nEndpoints:")
    print("  GET  /api/stocks                  - List stocks")
    print("  GET  /api/stocks/<symbol>         - Stock details")
    print("  GET  /api/stocks/<symbol>/filings - SEC filings")
    print("  GET  /api/stocks/<symbol>/debt    - Debt analysis")
    print("  POST /api/stocks/<symbol>/refresh - Refresh data")
    print("  GET  /api/stats                   - Statistics")
    print("  GET  /api/health                  - Health check")
    print("\n" + "="*60)
    print("\nStarting server on http://localhost:5000")
    print("="*60 + "\n")
    
    import os
    debug_mode = os.environ.get('FLASK_DEBUG', 'False') == 'True'
    host = os.environ.get('FLASK_HOST', '127.0.0.1')
    app.run(debug=debug_mode, host=host, port=5000)
