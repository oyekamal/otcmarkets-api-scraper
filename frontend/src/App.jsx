import React, { useState, useEffect, useMemo } from 'react';
import Filters from './components/Filters';
import StocksTable from './components/StocksTable';
import StockDetailModal from './components/StockDetailModal';
import { fetchStocks } from './services/api';
import './App.css';

function App() {
  const [stocks, setStocks] = useState([]);
  const [filteredStocks, setFilteredStocks] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [currentFilters, setCurrentFilters] = useState({});
  const [stats, setStats] = useState({ count: 0, pages: 0 });
  const [currentApiPage, setCurrentApiPage] = useState(1);
  const [selectedStock, setSelectedStock] = useState(null);

  // Load initial data on mount
  useEffect(() => {
    handleApplyFilters({});
  }, []);

  // Filter stocks based on search query
  const searchedStocks = useMemo(() => {
    if (!searchQuery.trim()) return filteredStocks;

    const query = searchQuery.toLowerCase();
    return filteredStocks.filter(stock =>
      stock.symbol?.toLowerCase().includes(query) ||
      stock.securityName?.toLowerCase().includes(query) ||
      stock.industry?.toLowerCase().includes(query) ||
      stock.country?.toLowerCase().includes(query)
    );
  }, [filteredStocks, searchQuery]);

  const handleApplyFilters = async (filters, page = 1) => {
    setIsLoading(true);
    setError(null);
    setCurrentFilters(filters);
    setCurrentApiPage(page);

    try {
      const result = await fetchStocks({ ...filters, page });
      setStocks(result.stocks);
      setFilteredStocks(result.stocks);
      setStats({ count: result.count, pages: result.pages });
      window.scrollTo({ top: 0, behavior: 'smooth' });
    } catch (err) {
      setError(err.message || 'Failed to fetch stocks');
      console.error('Error fetching stocks:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const handlePageChange = (page) => {
    handleApplyFilters(currentFilters, page);
  };

  const handlePreviousPage = () => {
    if (currentApiPage > 1) {
      handlePageChange(currentApiPage - 1);
    }
  };

  const handleNextPage = () => {
    if (currentApiPage < stats.pages) {
      handlePageChange(currentApiPage + 1);
    }
  };

  const handleExportCSV = () => {
    if (searchedStocks.length === 0) return;

    // Prepare CSV headers
    const headers = [
      'Symbol',
      'Company Name',
      'Market',
      'Security Type',
      'Price',
      'Volume',
      '1D %',
      '5D %',
      '4W %',
      '13W %',
      '52W %',
      'Country',
      'Industry',
      'Dividend Yield',
      'Caveat Emptor'
    ];

    // Prepare CSV rows
    const rows = searchedStocks.map(stock => [
      stock.symbol,
      stock.securityName,
      stock.market,
      stock.securityType,
      stock.price,
      stock.volume,
      stock.pct1Day,
      stock.pct5Day,
      stock.pct4Weeks,
      stock.pct13Weeks,
      stock.pct52Weeks,
      stock.country,
      stock.industry,
      stock.dividendYield,
      stock.caveatEmptor
    ]);

    // Create CSV content
    const csvContent = [
      headers.join(','),
      ...rows.map(row => row.map(cell => `"${cell || ''}"`).join(','))
    ].join('\n');

    // Download CSV file
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    const url = URL.createObjectURL(blob);
    link.setAttribute('href', url);
    link.setAttribute('download', `otc_stocks_${new Date().toISOString().split('T')[0]}.csv`);
    link.style.visibility = 'hidden';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <div className="app">
      <header className="app-header">
        <h1>OTC Markets Viewer</h1>
        <p className="subtitle">Browse and filter OTC market stocks in real-time</p>
      </header>

      <div className="app-content">
        <aside className="sidebar">
          <Filters
            onFilterChange={setCurrentFilters}
            onApplyFilters={handleApplyFilters}
            isLoading={isLoading}
          />
        </aside>

        <main className="main-content">
          {/* Search and Stats Bar */}
          <div className="search-bar">
            <div className="search-input-wrapper">
              <input
                type="text"
                className="search-input"
                placeholder="Search by symbol, company name, industry, or country..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
              />
              {searchQuery && (
                <button
                  className="clear-search"
                  onClick={() => setSearchQuery('')}
                  aria-label="Clear search"
                >
                  ×
                </button>
              )}
            </div>

            <button
              className="btn btn-export"
              onClick={handleExportCSV}
              disabled={searchedStocks.length === 0}
            >
              Export CSV
            </button>
          </div>

          {/* Stats */}
          {!isLoading && stats.count > 0 && (
            <div className="stats-bar">
              <div className="stat-item">
                <span className="stat-label">Total Results:</span>
                <span className="stat-value">{stats.count.toLocaleString()}</span>
              </div>
              <div className="stat-item">
                <span className="stat-label">Showing:</span>
                <span className="stat-value">{searchedStocks.length.toLocaleString()}</span>
              </div>
              <div className="stat-item">
                <span className="stat-label">API Page:</span>
                <span className="stat-value">{currentApiPage} of {stats.pages}</span>
              </div>
            </div>
          )}

          {/* API Pagination Controls */}
          {!isLoading && stats.pages > 1 && (
            <div className="api-pagination">
              <button
                className="btn btn-secondary"
                onClick={handlePreviousPage}
                disabled={currentApiPage === 1}
              >
                ← Previous Page
              </button>

              <div className="api-page-info">
                <span>API Page {currentApiPage} of {stats.pages}</span>
                <span className="page-range">
                  (Showing stocks {((currentApiPage - 1) * 100) + 1} - {Math.min(currentApiPage * 100, stats.count)} of {stats.count.toLocaleString()})
                </span>
              </div>

              <button
                className="btn btn-secondary"
                onClick={handleNextPage}
                disabled={currentApiPage === stats.pages}
              >
                Next Page →
              </button>
            </div>
          )}

          {/* Error Message */}
          {error && (
            <div className="error-message">
              <strong>Error:</strong> {error}
            </div>
          )}

          {/* Stocks Table */}
          <StocksTable 
            stocks={searchedStocks} 
            isLoading={isLoading} 
            onStockClick={(symbol) => setSelectedStock(symbol)}
          />
        </main>
      </div>

      {/* Stock Detail Modal */}
      {selectedStock && (
        <StockDetailModal 
          symbol={selectedStock} 
          onClose={() => setSelectedStock(null)} 
        />
      )}
    </div>
  );
}

export default App;
