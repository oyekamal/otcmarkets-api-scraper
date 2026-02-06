import React, { useState, useMemo } from 'react';
import { TABLE_COLUMNS } from '../utils/constants';

const StocksTable = ({ stocks, isLoading, onStockClick }) => {
  const [sortConfig, setSortConfig] = useState({ key: null, direction: 'asc' });
  const [currentPage, setCurrentPage] = useState(1);
  const itemsPerPage = 50;

  // Format cell value based on column type
  const formatValue = (value, format) => {
    if (value === null || value === undefined) return '-';

    switch (format) {
      case 'currency':
        return `$${Number(value).toFixed(2)}`;
      case 'number':
        return Number(value).toLocaleString();
      case 'percent':
        return value ? `${Number(value).toFixed(2)}%` : '-';
      default:
        return value;
    }
  };

  // Get cell class based on value (for percentage columns)
  const getCellClass = (value, format) => {
    if (format === 'percent' && value !== null && value !== undefined) {
      return value > 0 ? 'positive' : value < 0 ? 'negative' : '';
    }
    return '';
  };

  // Sort stocks
  const sortedStocks = useMemo(() => {
    if (!sortConfig.key) return stocks;

    const sorted = [...stocks].sort((a, b) => {
      const aValue = a[sortConfig.key];
      const bValue = b[sortConfig.key];

      if (aValue === null || aValue === undefined) return 1;
      if (bValue === null || bValue === undefined) return -1;

      if (typeof aValue === 'string') {
        return sortConfig.direction === 'asc'
          ? aValue.localeCompare(bValue)
          : bValue.localeCompare(aValue);
      }

      return sortConfig.direction === 'asc'
        ? aValue - bValue
        : bValue - aValue;
    });

    return sorted;
  }, [stocks, sortConfig]);

  // Paginate stocks
  const paginatedStocks = useMemo(() => {
    const startIndex = (currentPage - 1) * itemsPerPage;
    const endIndex = startIndex + itemsPerPage;
    return sortedStocks.slice(startIndex, endIndex);
  }, [sortedStocks, currentPage]);

  const totalPages = Math.ceil(sortedStocks.length / itemsPerPage);

  const handleSort = (key) => {
    setSortConfig(prev => ({
      key,
      direction: prev.key === key && prev.direction === 'asc' ? 'desc' : 'asc'
    }));
  };

  const handlePageChange = (page) => {
    setCurrentPage(page);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  if (isLoading) {
    return (
      <div className="stocks-table-container">
        <div className="loading">Loading stocks data...</div>
      </div>
    );
  }

  if (!stocks || stocks.length === 0) {
    return (
      <div className="stocks-table-container">
        <div className="no-data">No stocks found. Try adjusting your filters.</div>
      </div>
    );
  }

  return (
    <div className="stocks-table-container">
      <div className="table-header">
        <h3>
          Showing {paginatedStocks.length} of {sortedStocks.length} stocks
        </h3>
      </div>

      <div className="table-wrapper">
        <table className="stocks-table">
          <thead>
            <tr>
              {TABLE_COLUMNS.map(column => (
                <th
                  key={column.key}
                  onClick={() => column.sortable && handleSort(column.key)}
                  className={column.sortable ? 'sortable' : ''}
                >
                  {column.label}
                  {sortConfig.key === column.key && (
                    <span className="sort-indicator">
                      {sortConfig.direction === 'asc' ? ' ▲' : ' ▼'}
                    </span>
                  )}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {paginatedStocks.map((stock, index) => (
              <tr key={stock.securityId || index}>
                {TABLE_COLUMNS.map(column => (
                  <td
                    key={column.key}
                    className={`${getCellClass(stock[column.key], column.format)} ${column.key === 'symbol' ? 'clickable-symbol' : ''}`}
                    onClick={column.key === 'symbol' ? () => onStockClick && onStockClick(stock.symbol) : undefined}
                    style={column.key === 'symbol' ? { cursor: 'pointer', color: '#3b82f6', fontWeight: '600' } : {}}
                  >
                    {formatValue(stock[column.key], column.format)}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="pagination">
          <button
            className="pagination-btn"
            onClick={() => handlePageChange(currentPage - 1)}
            disabled={currentPage === 1}
          >
            Previous
          </button>

          <div className="pagination-numbers">
            {[...Array(totalPages)].map((_, index) => {
              const page = index + 1;
              // Show first, last, current, and pages around current
              if (
                page === 1 ||
                page === totalPages ||
                (page >= currentPage - 2 && page <= currentPage + 2)
              ) {
                return (
                  <button
                    key={page}
                    className={`pagination-btn ${page === currentPage ? 'active' : ''}`}
                    onClick={() => handlePageChange(page)}
                  >
                    {page}
                  </button>
                );
              } else if (page === currentPage - 3 || page === currentPage + 3) {
                return <span key={page} className="pagination-ellipsis">...</span>;
              }
              return null;
            })}
          </div>

          <button
            className="pagination-btn"
            onClick={() => handlePageChange(currentPage + 1)}
            disabled={currentPage === totalPages}
          >
            Next
          </button>
        </div>
      )}
    </div>
  );
};

export default StocksTable;
