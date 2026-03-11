# Backend API

## Development Setup

1. **Install dependencies**:
   ```bash
   cd /home/admin/.openclaw/workspace/web3-aggregator/src/backend/api
   pip install -r requirements.txt
   ```

2. **Run the API server**:
   ```bash
   uvicorn main:app --reload --port 8000
   ```

3. **API Endpoints**:
   - `GET /` - Health check
   - `GET /api/news` - Get news articles
     - Query parameters:
       - `sources`: Filter by source (e.g., `?sources=律动 (The Block)&sources=CoinDesk`)
       - `limit`: Limit number of results (default: 50)
   - `GET /api/prices` - Get BTC and ETH prices

## Integration with Frontend

The Vue frontend is configured to proxy API requests from `/api` to `http://localhost:8000/api` via Vite's proxy configuration in `vite.config.ts`.

## Data Sources

- **News**: Uses the RSS parser from `src/backend/data_sources/direct_feeds/rss_parser.py`
- **Prices**: Fetches real-time data from CoinGecko API with fallback to mock data

## Testing

Each data source module includes a test function that can be run independently:

```bash
python -m data_sources.news
python -m data_sources.prices
```