# Priority Web3 News Sources

Based on user input, the following sources should be prioritized for direct integration:

## Primary Sources
1. **律动 (The Block)** - Chinese Web3 news and analysis
   - URL: https://www.theblockbeats.info/
   - Language: Chinese
   - Focus: Web3, DeFi, NFTs, regulatory updates

2. **CoinDesk** - Leading English-language cryptocurrency and blockchain news
   - URL: https://www.coindesk.com/
   - Language: English
   - Focus: Bitcoin, Ethereum, DeFi, regulation, institutional adoption

3. **Cointelegraph** - Global cryptocurrency and blockchain news
   - URL: https://cointelegraph.com/
   - Language: English (with multiple language versions)
   - Focus: Market analysis, technical developments, regulatory news

## Integration Strategy
- These sources should be added as direct RSS/API feeds in addition to SearXNG aggregation
- Implement source-specific parsers to extract structured data
- Prioritize these sources in the relevance scoring algorithm
- Consider language detection and translation for Chinese content from 律动

## Additional Considerations
- Check if these sources have official APIs available
- If not, implement robust RSS feed parsing or web scraping with proper rate limiting
- Ensure compliance with terms of service and robots.txt
- Add source attribution and credibility indicators in the UI