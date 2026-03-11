# Key Decisions for Web3 Information Aggregator

## 1. Data Collection Strategy
- **Primary News Source**: Using SearXNG for privacy-focused, multi-engine news aggregation
  - Successfully tested with Web3-related queries
  - Returns diverse sources including Business Insider, Yahoo News, Forbes
  - Configurable by category (news, general, etc.)
- **Advantage**: Avoids direct API dependencies on individual news sites
- **Consideration**: May need to supplement with direct RSS feeds for key Web3 publications

## 2. Technical Architecture
- **Backend**: Python with asyncio for efficient concurrent data collection
- **Frontend**: React with TypeScript (to be confirmed)
- **Database**: PostgreSQL for structured data + Redis for caching
- **Search**: Elasticsearch for full-text capabilities

## 3. Content Sources Prioritization
Based on initial SearXNG testing, we should prioritize:
1. **Mainstream financial news** (Business Insider, Yahoo Finance, Forbes)
2. **Web3-specific publications** (CoinDesk, The Block, Decrypt)
3. **Regulatory sources** (SEC, EU Commission, MAS Singapore)
4. **Social platforms** (Twitter/X for real-time updates)
5. **Discussion forums** (Reddit r/ethereum, r/bitcoin)

## 4. MVP Scope Definition
For the first iteration (2 weeks), focus on:
- Basic dashboard with card layout
- SearXNG-powered news aggregation for Web3 topics
- Real-time BTC/ETH price display (using CoinGecko API)
- Simple filtering by content type
- Responsive design for mobile/desktop

## 5. Next Steps
1. Set up cryptocurrency price integration
2. Create initial wireframes/mockups
3. Research specific Web3 news sources to add as direct feeds
4. Investigate regulatory source APIs/scraping strategies
5. Confirm frontend framework choice

## Open Questions
- Should we implement user accounts in MVP or keep it anonymous?
- What level of customization should be available in MVP?
- How frequently should we poll for new content?
- What are the most important Web3 discussion forums to monitor?