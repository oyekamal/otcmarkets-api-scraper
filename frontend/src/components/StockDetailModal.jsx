import React, { useState, useEffect } from 'react';
import { 
  fetchStockDetails, 
  fetchStockFilings, 
  fetchDebtAnalysis, 
  refreshStockData 
} from '../services/api';
import './StockDetailModal.css';

const StockDetailModal = ({ symbol, onClose }) => {
  const [activeTab, setActiveTab] = useState('debt');
  const [stockData, setStockData] = useState(null);
  const [filings, setFilings] = useState([]);
  const [debtData, setDebtData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (symbol) {
      loadAllData();
    }
  }, [symbol]);

  const loadAllData = async () => {
    setLoading(true);
    setError(null);

    try {
      // Load stock details
      const stockResponse = await fetchStockDetails(symbol);
      if (stockResponse.success) {
        setStockData(stockResponse.stock);
      }

      // Load filings
      const filingsResponse = await fetchStockFilings(symbol);
      if (filingsResponse.success) {
        setFilings(filingsResponse.filings || []);
      }

      // Load debt analysis (may not exist for all stocks)
      try {
        const debtResponse = await fetchDebtAnalysis(symbol);
        if (debtResponse.success) {
          setDebtData(debtResponse);
        }
      } catch (debtErr) {
        // It's okay if debt analysis doesn't exist yet
        console.log('No debt analysis available:', debtErr.message);
        setDebtData(null);
      }
    } catch (err) {
      console.error('Error loading data:', err);
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleRefresh = async () => {
    setRefreshing(true);
    try {
      await refreshStockData(symbol);
      await loadAllData();
    } catch (err) {
      console.error('Error refreshing data:', err);
      setError(err.message);
    } finally {
      setRefreshing(false);
    }
  };

  const formatCurrency = (value) => {
    if (!value || isNaN(value)) return 'N/A';
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 0,
      maximumFractionDigits: 0
    }).format(value);
  };

  const formatDate = (dateString) => {
    if (!dateString) return 'N/A';
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric'
    });
  };

  const getRiskColor = (riskLevel) => {
    const colors = {
      'LOW': '#10b981',
      'MEDIUM': '#f59e0b',
      'HIGH': '#f97316',
      'CRITICAL': '#ef4444'
    };
    return colors[riskLevel] || '#6b7280';
  };

  const getRiskIcon = (riskLevel) => {
    const icons = {
      'LOW': '🟢',
      'MEDIUM': '🟡',
      'HIGH': '🟠',
      'CRITICAL': '🔴'
    };
    return icons[riskLevel] || '⚪';
  };

  if (!symbol) return null;

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        {/* Header */}
        <div className="modal-header">
          <div>
            <h2>{symbol}</h2>
            {stockData && <p className="company-name">{stockData.securityName}</p>}
          </div>
          <div className="header-actions">
            <button 
              className="refresh-button"
              onClick={handleRefresh}
              disabled={refreshing}
            >
              {refreshing ? '⟳ Refreshing...' : '↻ Refresh Data'}
            </button>
            <button className="close-button" onClick={onClose}>✕</button>
          </div>
        </div>

        {/* Tabs */}
        <div className="modal-tabs">
          <button
            className={`tab ${activeTab === 'debt' ? 'active' : ''}`}
            onClick={() => setActiveTab('debt')}
          >
            💰 Debt Analysis
          </button>
          <button
            className={`tab ${activeTab === 'filings' ? 'active' : ''}`}
            onClick={() => setActiveTab('filings')}
          >
            📄 SEC Filings ({filings.length})
          </button>
          <button
            className={`tab ${activeTab === 'stats' ? 'active' : ''}`}
            onClick={() => setActiveTab('stats')}
          >
            📊 Quick Stats
          </button>
        </div>

        {/* Content */}
        <div className="modal-body">
          {loading && <div className="loading">Loading data...</div>}
          {error && <div className="error">Error: {error}</div>}

          {!loading && activeTab === 'debt' && (
            <div className="debt-content">
              {debtData ? (
                <>
                  {/* Risk Banner */}
                  <div 
                    className="risk-banner"
                    style={{ 
                      backgroundColor: getRiskColor(debtData.risk_assessment?.level) + '20',
                      borderLeft: `4px solid ${getRiskColor(debtData.risk_assessment?.level)}`
                    }}
                  >
                    <div className="risk-header">
                      <span className="risk-icon">{getRiskIcon(debtData.risk_assessment?.level)}</span>
                      <span className="risk-level">{debtData.risk_assessment?.level || 'UNKNOWN'} RISK</span>
                      <span className="risk-score">Score: {debtData.risk_assessment?.score || 0}/100</span>
                    </div>
                    {debtData.risk_assessment?.factors && debtData.risk_assessment.factors.length > 0 && (
                      <div className="risk-factors">
                        <strong>Key Risk Factors:</strong>
                        <ul>
                          {debtData.risk_assessment.factors.map((factor, idx) => (
                            <li key={idx}>{factor}</li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>

                  {/* Debt Summary */}
                  <div className="debt-summary">
                    <h3>Debt Overview</h3>
                    <div className="debt-grid">
                      <div className="debt-card">
                        <div className="debt-label">Total Debt</div>
                        <div className="debt-value">{formatCurrency(debtData.debt_summary?.total_debt)}</div>
                      </div>
                      <div className="debt-card">
                        <div className="debt-label">Long-Term</div>
                        <div className="debt-value">{formatCurrency(debtData.debt_summary?.long_term_debt)}</div>
                      </div>
                      <div className="debt-card">
                        <div className="debt-label">Short-Term</div>
                        <div className="debt-value">{formatCurrency(debtData.debt_summary?.short_term_debt)}</div>
                      </div>
                      <div className="debt-card">
                        <div className="debt-label">Convertible</div>
                        <div className="debt-value">{formatCurrency(debtData.debt_summary?.convertible_debt)}</div>
                      </div>
                    </div>
                  </div>

                  {/* Maturity Schedule */}
                  {debtData.maturity_schedule && (
                    <div className="maturity-section">
                      <h3>Debt Maturity Timeline</h3>
                      <div className="maturity-grid">
                        <div className="maturity-item">
                          <span className="maturity-label">Due in 6 months:</span>
                          <span className="maturity-amount">{formatCurrency(debtData.maturity_schedule.debt_due_6months)}</span>
                        </div>
                        <div className="maturity-item">
                          <span className="maturity-label">Due in 1 year:</span>
                          <span className="maturity-amount">{formatCurrency(debtData.maturity_schedule.debt_due_1year)}</span>
                        </div>
                        <div className="maturity-item">
                          <span className="maturity-label">Due in 2 years:</span>
                          <span className="maturity-amount">{formatCurrency(debtData.maturity_schedule.debt_due_2years)}</span>
                        </div>
                        {debtData.maturity_schedule.nearest_maturity_date && (
                          <div className="maturity-item urgent">
                            <span className="maturity-label">⚠️ Nearest Maturity:</span>
                            <span className="maturity-amount">
                              {formatDate(debtData.maturity_schedule.nearest_maturity_date)}
                              {debtData.maturity_schedule.days_until_maturity && (
                                <span className="days-countdown"> ({debtData.maturity_schedule.days_until_maturity} days)</span>
                              )}
                            </span>
                          </div>
                        )}
                      </div>
                    </div>
                  )}

                  {/* Financial Ratios */}
                  {debtData.ratios && (
                    <div className="ratios-section">
                      <h3>Financial Ratios</h3>
                      <div className="ratios-grid">
                        <div className="ratio-item">
                          <span className="ratio-label">Debt-to-Equity:</span>
                          <span className="ratio-value">{debtData.ratios.debt_to_equity || 'N/A'}</span>
                        </div>
                        <div className="ratio-item">
                          <span className="ratio-label">Debt-to-Revenue:</span>
                          <span className="ratio-value">{debtData.ratios.debt_to_revenue || 'N/A'}</span>
                        </div>
                        <div className="ratio-item">
                          <span className="ratio-label">Interest Coverage:</span>
                          <span className="ratio-value">{debtData.ratios.interest_coverage || 'N/A'}</span>
                        </div>
                      </div>
                    </div>
                  )}

                  {/* Metadata */}
                  {debtData.metadata && (
                    <div className="metadata-section">
                      <div className="metadata-item">
                        <strong>Data Quality:</strong> {debtData.metadata.data_quality || 'Unknown'}
                      </div>
                      <div className="metadata-item">
                        <strong>Last Filing:</strong> {formatDate(debtData.metadata.last_filing_date)}
                      </div>
                      <div className="metadata-item">
                        <strong>Form Type:</strong> {debtData.metadata.form_type || 'N/A'}
                      </div>
                      {debtData.metadata.filing_url && (
                        <div className="metadata-item">
                          <a href={debtData.metadata.filing_url} target="_blank" rel="noopener noreferrer">
                            📎 View Original Filing
                          </a>
                        </div>
                      )}
                    </div>
                  )}
                </>
              ) : (
                <div className="no-data">
                  <p>No debt analysis available for this stock.</p>
                  <button onClick={handleRefresh} className="fetch-button">
                    Fetch SEC Data
                  </button>
                </div>
              )}
            </div>
          )}

          {!loading && activeTab === 'filings' && (
            <div className="filings-content">
              {filings.length > 0 ? (
                <div className="filings-list">
                  {filings.map((filing, idx) => (
                    <div key={idx} className="filing-item">
                      <div className="filing-header">
                        <span className="filing-type">{filing.form_type}</span>
                        <span className="filing-date">{formatDate(filing.filing_date)}</span>
                      </div>
                      <div className="filing-details">
                        <div>Period End: {formatDate(filing.period_end_date)}</div>
                        <div>Accession: {filing.accession_number}</div>
                      </div>
                      {filing.filing_url && (
                        <a 
                          href={filing.filing_url} 
                          target="_blank" 
                          rel="noopener noreferrer"
                          className="filing-link"
                        >
                          View Filing →
                        </a>
                      )}
                    </div>
                  ))}
                </div>
              ) : (
                <div className="no-data">
                  <p>No SEC filings found for this stock.</p>
                </div>
              )}
            </div>
          )}

          {!loading && activeTab === 'stats' && stockData && (
            <div className="stats-content">
              <div className="stats-grid">
                <div className="stat-card">
                  <div className="stat-label">Symbol</div>
                  <div className="stat-value">{stockData.symbol}</div>
                </div>
                <div className="stat-card">
                  <div className="stat-label">Price</div>
                  <div className="stat-value">${stockData.price}</div>
                </div>
                <div className="stat-card">
                  <div className="stat-label">Market</div>
                  <div className="stat-value">{stockData.market}</div>
                </div>
                <div className="stat-card">
                  <div className="stat-label">Volume</div>
                  <div className="stat-value">{stockData.volume?.toLocaleString() || 'N/A'}</div>
                </div>
                <div className="stat-card">
                  <div className="stat-label">Industry</div>
                  <div className="stat-value">{stockData.industry || 'N/A'}</div>
                </div>
                <div className="stat-card">
                  <div className="stat-label">Filings Count</div>
                  <div className="stat-value">{stockData.filing_count || 0}</div>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default StockDetailModal;
