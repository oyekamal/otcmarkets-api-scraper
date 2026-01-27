import axios from 'axios';

// Use the Vite proxy to avoid CORS issues
// The proxy is configured in vite.config.js to forward /api requests
const API_BASE_URL = '/api';

/**
 * Fetches OTC stocks from the API with optional filters
 * @param {Object} filters - Filter options
 * @param {string[]} filters.markets - Array of market IDs (e.g., ['1', '10'])
 * @param {string[]} filters.securityTypes - Array of security types
 * @param {string[]} filters.countries - Array of countries
 * @param {boolean} filters.caveatEmptor - Include Caveat Emptor stocks
 * @param {number} filters.page - Page number (default: 1)
 * @param {number} filters.pageSize - Results per page (default: 100)
 * @returns {Promise<Object>} { stocks: [], count: number, pages: number }
 */
export const fetchStocks = async (filters = {}) => {
  try {
    const params = {
      pageSize: filters.pageSize || 100,
      page: filters.page || 1
    };

    // Add market filter if provided
    if (filters.markets && filters.markets.length > 0) {
      params.market = filters.markets.join(',');
    }

    // Add security type filter if provided
    if (filters.securityTypes && filters.securityTypes.length > 0) {
      params.securityType = filters.securityTypes.join(',');
    }

    // Add country filter if provided
    if (filters.countries && filters.countries.length > 0) {
      params.country = filters.countries.join(',');
    }

    // Add caveat emptor filter if provided
    if (filters.caveatEmptor !== undefined) {
      params.ce = filters.caveatEmptor;
    }

    const response = await axios.get(API_BASE_URL, { params });

    // First, check if response.data itself is a string that needs parsing
    let data = response.data;
    if (typeof data === 'string') {
      data = JSON.parse(data);
    }

    // The API returns stocks as a double-encoded JSON string
    // We need to parse it if it's still a string
    let stocks = [];
    if (data.stocks) {
      try {
        // Check if stocks is still a string that needs parsing
        if (typeof data.stocks === 'string') {
          stocks = JSON.parse(data.stocks);
        } else if (Array.isArray(data.stocks)) {
          stocks = data.stocks;
        }
      } catch (error) {
        console.error('Error parsing stocks data:', error);
        stocks = [];
      }
    }

    return {
      stocks: stocks,
      count: data.count || 0,
      pages: data.pages || 0
    };
  } catch (error) {
    console.error('Error fetching stocks:', error);
    throw error;
  }
};

/**
 * Fetches all stocks across all pages
 * @param {Object} filters - Filter options
 * @param {Function} onProgress - Progress callback (currentPage, totalPages)
 * @returns {Promise<Array>} Array of all stocks
 */
export const fetchAllStocks = async (filters = {}, onProgress = null) => {
  try {
    // Fetch first page to get total pages
    const firstPageResult = await fetchStocks({ ...filters, page: 1 });
    const { pages, count } = firstPageResult;
    let allStocks = [...firstPageResult.stocks];

    if (onProgress) {
      onProgress(1, pages, allStocks.length, count);
    }

    // Fetch remaining pages
    if (pages > 1) {
      const promises = [];
      for (let page = 2; page <= pages; page++) {
        promises.push(
          fetchStocks({ ...filters, page }).then(result => {
            if (onProgress) {
              onProgress(page, pages, allStocks.length + result.stocks.length, count);
            }
            return result.stocks;
          })
        );

        // Add delay to respect rate limiting
        await new Promise(resolve => setTimeout(resolve, 500));
      }

      const results = await Promise.all(promises);
      results.forEach(stocks => {
        allStocks = [...allStocks, ...stocks];
      });
    }

    return allStocks;
  } catch (error) {
    console.error('Error fetching all stocks:', error);
    throw error;
  }
};
