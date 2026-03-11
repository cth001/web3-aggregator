# Backend Structure

## Data Collection Modules

### 1. News Aggregator
- Uses SearXNG for privacy-focused news collection
- Configurable search queries for Web3 topics
- Scheduled polling for fresh content

### 2. Social Media Monitor
- Twitter/X API integration
- LinkedIn API integration
- Tracking of key Web3 influencers and companies

### 3. Regulatory Tracker
- Scraping of government websites
- Monitoring of official announcements
- Categorization by jurisdiction

### 4. Forum Monitor
- Reddit API integration
- Discord bot for key Web3 servers
- Specialized forum scraping (BitcoinTalk, etc.)

### 5. 自媒体 Content Tracker
- YouTube Data API
- Medium API
- Substack RSS feeds
- Other relevant content platforms

### 6. Cryptocurrency Price Feed
- CoinGecko API integration
- Real-time WebSocket updates
- Historical data storage

## Processing Pipeline

### Content Processing
- Deduplication algorithms
- Relevance scoring for Web3 context
- Sentiment analysis
- Entity extraction (projects, tokens, people)

### Storage
- PostgreSQL schema design
- Redis caching strategy
- Elasticsearch indexing

## API Endpoints

### REST API
- `/api/news` - News articles
- `/api/social` - Social media posts
- `/api/regulatory` - Regulatory updates
- `/api/forums` - Forum discussions
- `/api/media` -自媒体 content
- `/api/prices` - Cryptocurrency prices

### WebSocket
- `/ws/prices` - Real-time price updates