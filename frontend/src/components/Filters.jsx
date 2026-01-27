import React, { useState } from 'react';
import { MARKETS, SECURITY_TYPES, COUNTRIES } from '../utils/constants';

const Filters = ({ onFilterChange, onApplyFilters, isLoading }) => {
  const [selectedMarkets, setSelectedMarkets] = useState([]);
  const [selectedSecurityTypes, setSelectedSecurityTypes] = useState([]);
  const [selectedCountries, setSelectedCountries] = useState([]);
  const [caveatEmptor, setCaveatEmptor] = useState(false);
  const [showMarketDropdown, setShowMarketDropdown] = useState(false);
  const [showSecurityDropdown, setShowSecurityDropdown] = useState(false);
  const [showCountryDropdown, setShowCountryDropdown] = useState(false);

  const handleMarketToggle = (marketId) => {
    const updated = selectedMarkets.includes(marketId)
      ? selectedMarkets.filter(id => id !== marketId)
      : [...selectedMarkets, marketId];
    setSelectedMarkets(updated);
  };

  const handleSecurityTypeToggle = (type) => {
    const updated = selectedSecurityTypes.includes(type)
      ? selectedSecurityTypes.filter(t => t !== type)
      : [...selectedSecurityTypes, type];
    setSelectedSecurityTypes(updated);
  };

  const handleCountryToggle = (country) => {
    const updated = selectedCountries.includes(country)
      ? selectedCountries.filter(c => c !== country)
      : [...selectedCountries, country];
    setSelectedCountries(updated);
  };

  const handleApplyFilters = () => {
    const filters = {
      markets: selectedMarkets,
      securityTypes: selectedSecurityTypes,
      countries: selectedCountries,
      caveatEmptor
    };
    onApplyFilters(filters);
  };

  const handleReset = () => {
    setSelectedMarkets([]);
    setSelectedSecurityTypes([]);
    setSelectedCountries([]);
    setCaveatEmptor(false);
    onApplyFilters({
      markets: [],
      securityTypes: [],
      countries: [],
      caveatEmptor: false
    });
  };

  return (
    <div className="filters-container">
      <h2>Filters</h2>

      {/* Market Filter */}
      <div className="filter-group">
        <label>Market</label>
        <div className="dropdown">
          <button
            className="dropdown-toggle"
            onClick={() => setShowMarketDropdown(!showMarketDropdown)}
            type="button"
          >
            {selectedMarkets.length > 0
              ? `${selectedMarkets.length} selected`
              : 'All Markets'}
          </button>
          {showMarketDropdown && (
            <div className="dropdown-menu">
              {MARKETS.map(market => (
                <label key={market.id} className="dropdown-item">
                  <input
                    type="checkbox"
                    checked={selectedMarkets.includes(market.id)}
                    onChange={() => handleMarketToggle(market.id)}
                  />
                  <span>{market.name}</span>
                </label>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Security Type Filter */}
      <div className="filter-group">
        <label>Security Type</label>
        <div className="dropdown">
          <button
            className="dropdown-toggle"
            onClick={() => setShowSecurityDropdown(!showSecurityDropdown)}
            type="button"
          >
            {selectedSecurityTypes.length > 0
              ? `${selectedSecurityTypes.length} selected`
              : 'All Types'}
          </button>
          {showSecurityDropdown && (
            <div className="dropdown-menu">
              {SECURITY_TYPES.map(type => (
                <label key={type} className="dropdown-item">
                  <input
                    type="checkbox"
                    checked={selectedSecurityTypes.includes(type)}
                    onChange={() => handleSecurityTypeToggle(type)}
                  />
                  <span>{type}</span>
                </label>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Country Filter */}
      <div className="filter-group">
        <label>Country</label>
        <div className="dropdown">
          <button
            className="dropdown-toggle"
            onClick={() => setShowCountryDropdown(!showCountryDropdown)}
            type="button"
          >
            {selectedCountries.length > 0
              ? `${selectedCountries.length} selected`
              : 'All Countries'}
          </button>
          {showCountryDropdown && (
            <div className="dropdown-menu scrollable">
              {COUNTRIES.map(country => (
                <label key={country} className="dropdown-item">
                  <input
                    type="checkbox"
                    checked={selectedCountries.includes(country)}
                    onChange={() => handleCountryToggle(country)}
                  />
                  <span>{country}</span>
                </label>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Caveat Emptor Filter */}
      <div className="filter-group">
        <label className="checkbox-label">
          <input
            type="checkbox"
            checked={caveatEmptor}
            onChange={(e) => setCaveatEmptor(e.target.checked)}
          />
          <span>Include Caveat Emptor</span>
        </label>
      </div>

      {/* Action Buttons */}
      <div className="filter-actions">
        <button
          className="btn btn-primary"
          onClick={handleApplyFilters}
          disabled={isLoading}
        >
          {isLoading ? 'Loading...' : 'Apply Filters'}
        </button>
        <button
          className="btn btn-secondary"
          onClick={handleReset}
          disabled={isLoading}
        >
          Reset
        </button>
      </div>
    </div>
  );
};

export default Filters;
