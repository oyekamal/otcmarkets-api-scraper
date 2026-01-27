// Market Types
export const MARKETS = [
  { id: '1', name: 'OTCQX' },
  { id: '10', name: 'OTCQB' },
  { id: '20', name: 'Pink' },
  { id: '21', name: 'OTCID' },
  { id: '30', name: 'Grey Market' },
  { id: '40', name: 'Expert Market' }
];

// Security Types
export const SECURITY_TYPES = [
  'Common Stock',
  'Preferred Stock',
  'ADRs',
  'Foreign Ordinary Shares',
  'Warrants',
  'Units',
  'Rights',
  'ETFs',
  'Fund',
  'Structured Product',
  'New York Registry Shs',
  'Other Security Type'
];

// Countries
export const COUNTRIES = [
  'USA',
  'Canada',
  'Argentina',
  'Armenia',
  'Australia',
  'Austria',
  'Bahamas',
  'Barbados',
  'Belarus',
  'Belgium',
  'Belize',
  'Bermuda',
  'Bolivia',
  'Brazil',
  'British Virgin Islands',
  'Bulgaria',
  'Cayman Islands',
  'Chile',
  'China',
  'Colombia',
  'Costa Rica',
  'Cyprus',
  'Czech Republic',
  'Denmark',
  'Dominican Republic',
  'Egypt',
  'El Salvador',
  'Eritrea',
  'Faeroe Islands',
  'Finland',
  'United Kingdom',
  'United Republic of Tanzania'
];

// Table Columns Configuration
export const TABLE_COLUMNS = [
  { key: 'symbol', label: 'Symbol', sortable: true },
  { key: 'securityName', label: 'Company Name', sortable: true },
  { key: 'market', label: 'Market', sortable: true },
  { key: 'securityType', label: 'Type', sortable: true },
  { key: 'price', label: 'Price', sortable: true, format: 'currency' },
  { key: 'volume', label: 'Volume', sortable: true, format: 'number' },
  { key: 'pct1Day', label: '1D %', sortable: true, format: 'percent' },
  { key: 'pct5Day', label: '5D %', sortable: true, format: 'percent' },
  { key: 'country', label: 'Country', sortable: true },
  { key: 'industry', label: 'Industry', sortable: true }
];
