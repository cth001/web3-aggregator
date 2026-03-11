#!/usr/bin/env python3
"""
Web3 News Aggregator using SearXNG
This module handles fetching and processing news related to Web3 from SearXNG.
"""

import os
import json
import asyncio
import httpx
from typing import List, Dict, Optional
from urllib.parse import urlencode

# Configuration
SEARXNG_URL = os.getenv("SEARXNG_URL", "http://localhost:8080")
WEB3_NEWS_QUERIES = [
    "web3",
    "blockchain",
    "ethereum",
    "bitcoin",
    "defi",
    "nft",
    "crypto regulation",
    "web3 startup"
]

class SearXNGNewsAggregator:
    def __init__(self, base_url: str = SEARXNG_URL):
        self.base_url = base_url
        self.client = httpx.AsyncClient(timeout=30.0, verify=False)
        
    async def fetch_news(self, query: str, limit: int = 10) -> List[Dict]:
        """
        Fetch news articles related to the given query from SearXNG.
        
        Args:
            query: Search query string
            limit: Number of results to return
            
        Returns:
            List of news articles with title, url, content, source, and timestamp
        """
        params = {
            "q": query,
            "format": "json",
            "categories": "news",
            "language": "en"
        }
        
        try:
            response = await self.client.get(
                f"{self.base_url}/search",
                params=params
            )
            response.raise_for_status()
            
            data = response.json()
            results = data.get("results", [])[:limit]
            
            # Process results into standardized format
            processed_results = []
            for result in results:
                processed_results.append({
                    "title": result.get("title", ""),
                    "url": result.get("url", ""),
                    "content": result.get("content", ""),
                    "source": ", ".join(result.get("engines", [])),
                    "timestamp": result.get("publishedDate", None),
                    "query": query
                })
                
            return processed_results
            
        except Exception as e:
            print(f"Error fetching news for query '{query}': {e}")
            return []
    
    async def fetch_all_web3_news(self, limit_per_query: int = 5) -> List[Dict]:
        """
        Fetch news for all Web3-related queries and combine results.
        
        Args:
            limit_per_query: Number of results per query
            
        Returns:
            Combined list of news articles
        """
        tasks = []
        for query in WEB3_NEWS_QUERIES:
            tasks.append(self.fetch_news(query, limit_per_query))
            
        results = await asyncio.gather(*tasks)
        
        # Flatten results
        all_news = []
        for result_list in results:
            all_news.extend(result_list)
            
        # Remove duplicates based on URL
        seen_urls = set()
        unique_news = []
        for article in all_news:
            if article["url"] not in seen_urls:
                seen_urls.add(article["url"])
                unique_news.append(article)
                
        return unique_news
    
    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()

# Example usage
if __name__ == "__main__":
    def main():
        loop = asyncio.new_event_loop()
        aggregator = SearXNGNewsAggregator()
        news = loop.run_until_complete(aggregator.fetch_all_web3_news(limit_per_query=3))
        print(f"Fetched {len(news)} unique news articles")
        for article in news[:5]:  # Print first 5
            print(f"- {article['title']} ({article['source']})")
        loop.run_until_complete(aggregator.close())
        loop.close()
        
    main()