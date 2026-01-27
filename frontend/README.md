# OTC Markets Viewer - Frontend

A modern React application for browsing and filtering OTC (Over-The-Counter) market stocks in real-time.

## Features

- **Real-time Data Fetching**: Direct integration with OTC Markets API
- **Advanced Filtering**: Filter by market, security type, country, and Caveat Emptor status
- **Search Functionality**: Search stocks by symbol, company name, industry, or country
- **API Pagination**: Navigate through all pages of results from the API (100 stocks per page)
- **Sortable Table**: Click column headers to sort data
- **Client-side Pagination**: Additional pagination for displaying stocks (50 per page)
- **Export to CSV**: Download filtered results as CSV
- **Responsive Design**: Works on desktop, tablet, and mobile devices
- **Performance Metrics**: View 1-day, 5-day, 4-week, 13-week, and 52-week performance

## Tech Stack

- **React 18** - Modern React with hooks
- **Vite** - Fast build tool and dev server
- **Axios** - HTTP client for API requests
- **CSS3** - Custom styling with CSS variables

## Prerequisites

- Node.js (v18 or higher)
- npm or yarn

## Installation

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

## Running the Application

### Development Mode

Start the development server:
```bash
npm run dev
```

The application will open at [http://localhost:3000](http://localhost:3000)

### Production Build

Build for production:
```bash
npm run build
```

Preview production build:
```bash
npm run preview
```

## Project Structure

```
frontend/
├── public/              # Static assets
├── src/
│   ├── components/      # React components
│   │   ├── Filters.jsx  # Filter sidebar component
│   │   └── StocksTable.jsx  # Stock data table component
│   ├── services/        # API services
│   │   └── api.js       # OTC Markets API integration
│   ├── utils/           # Utility functions and constants
│   │   └── constants.js # Market types, security types, countries
│   ├── App.jsx          # Main application component
│   ├── App.css          # Application styles
│   ├── main.jsx         # Application entry point
│   └── index.css        # Global styles
├── index.html           # HTML template
├── vite.config.js       # Vite configuration
└── package.json         # Project dependencies
```

## Available Filters

### Markets
- OTCQX - Premium tier
- OTCQB - Venture tier
- Pink - Open market
- OTCID - Limited quotation
- Grey Market - No market maker
- Expert Market - Expert investors only

### Security Types
- Common Stock
- Preferred Stock
- ADRs
- Foreign Ordinary Shares
- Warrants
- Units
- Rights
- ETFs
- Fund
- Structured Product
- New York Registry Shares
- Other Security Type

### Countries
31 countries including USA, Canada, United Kingdom, Australia, and more.

### Additional Filters
- Caveat Emptor toggle - Include/exclude stocks with investor warnings

## API Integration

The application fetches data directly from the OTC Markets API:
- **Endpoint**: `https://www.otcmarkets.com/research/stock-screener/api`
- **Method**: GET
- **No Authentication Required**

### API Parameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| `pageSize` | Results per page (max: 100) | `100` |
| `page` | Page number | `1` |
| `market` | Comma-separated market IDs | `1,10,20` |
| `securityType` | Comma-separated security types | `Common Stock,ADRs` |
| `country` | Comma-separated countries | `USA,Canada` |
| `ce` | Include Caveat Emptor stocks | `true` or `false` |

## Data Fields

The application displays the following key fields:

- Symbol
- Company Name
- Market
- Security Type
- Current Price
- Trading Volume
- Performance (1D, 5D, 4W, 13W, 52W)
- Country
- Industry
- Dividend Yield
- Caveat Emptor Status

## Features in Detail

### Search
- Real-time search across symbol, company name, industry, and country
- Search is applied to filtered results

### Sorting
- Click any column header to sort
- Toggle between ascending and descending order
- Visual indicator shows current sort column and direction

### Pagination

The application has two levels of pagination:

**API Pagination:**
- Fetches 100 stocks per page from the OTC Markets API
- Use "Previous Page" / "Next Page" buttons to load different pages from the API
- Shows which API page you're viewing (e.g., "API Page 2 of 45")
- Displays the range of stocks being shown (e.g., "Showing stocks 101-200 of 4,418")

**Client-side Pagination:**
- Displays 50 stocks per page from the currently loaded API results
- Smart pagination shows first, last, current, and nearby pages
- Smooth scroll to top on page change
- Pagination controls at the bottom of the table

### Export
- Export current filtered/searched results to CSV
- Includes all major data fields
- Filename includes current date

## Integration with Django Backend

This frontend is designed to work with a Django backend. To integrate:

1. **Update API Service** ([src/services/api.js](src/services/api.js)):
   - Change `API_BASE_URL` to point to your Django API endpoint
   - Add authentication headers if required

2. **Django CORS Setup**:
   ```python
   # settings.py
   INSTALLED_APPS = [
       ...
       'corsheaders',
   ]

   MIDDLEWARE = [
       'corsheaders.middleware.CorsMiddleware',
       ...
   ]

   CORS_ALLOWED_ORIGINS = [
       "http://localhost:3000",
   ]
   ```

3. **Django API Endpoint Structure**:
   ```python
   # Expected JSON response format
   {
       "stocks": [...],  # Array of stock objects
       "count": 1000,    # Total count
       "pages": 10       # Total pages
   }
   ```

## Performance Considerations

- **Pagination**: Large datasets are paginated on the client side
- **Memoization**: Search and sort operations are memoized with `useMemo`
- **Lazy Loading**: Components render only visible data
- **Debouncing**: Consider adding debounce to search input for better performance

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## Troubleshooting

### CORS Issues
If you encounter CORS errors when fetching data:
1. Check browser console for specific error
2. Ensure the API endpoint allows requests from your origin
3. Use the Vite proxy configuration (already set up in `vite.config.js`)

### API Rate Limiting
The OTC Markets API may have rate limits:
- The application includes a 500ms delay between paginated requests
- Consider implementing caching for frequently accessed data

### Data Not Loading
1. Check network tab in browser dev tools
2. Verify API endpoint is accessible
3. Check console for error messages
4. Ensure filters are not too restrictive

## Future Enhancements

- [ ] Advanced charts and visualizations
- [ ] Stock detail modal with full information
- [ ] Favorites/watchlist functionality
- [ ] Historical data comparison
- [ ] Export to multiple formats (JSON, Excel)
- [ ] Dark mode toggle
- [ ] User preferences persistence (localStorage)
- [ ] Real-time updates via WebSocket
- [ ] Performance analytics dashboard

## Contributing

1. Create a feature branch
2. Make your changes
3. Test thoroughly
4. Submit a pull request

## License

This project is for educational and research purposes.

## Support

For issues or questions:
- Check the main project README
- Review API documentation
- Check browser console for errors

---

Built with React and Vite
