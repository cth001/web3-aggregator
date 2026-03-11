#!/usr/bin/env python3
"""
RSS Feed Parser for Priority Web3 News Sources
Handles parsing of RSS feeds from 律动, CoinDesk, and Cointelegraph.
"""

import asyncio
import feedparser
import httpx
from typing import List, Dict
from datetime import datetime
import json
import os

# Load source configuration
CONFIG_PATH = os.path.join(os.path.dirname(__file__), 'updated_source_config.json')
with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
    SOURCE_CONFIG = json.load(f)

class RSSFeedParser:
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=30.0, follow_redirects=True)
        
    async def fetch_feed(self, feed_url: str) -> Dict:
        """Fetch and parse RSS feed."""
        try:
            response = await self.client.get(feed_url)
            response.raise_for_status()
            
            # Parse RSS feed
            feed = feedparser.parse(response.text)
            return feed
            
        except Exception as e:
            print(f"Error fetching RSS feed {feed_url}: {e}")
            return {}
    
    def process_feed_entries(self, feed: Dict, source_info: Dict) -> List[Dict]:
        """Process RSS entries into standardized format."""
        entries = []
        
        for entry in feed.get('entries', []):
            # Extract publication date
            pub_date = None
            if hasattr(entry, 'published'):
                try:
                    pub_date = datetime.strptime(entry.published, '%a, %d %b %Y %H:%M:%S %z')
                except:
                    # Try alternative date formats
                    try:
                        pub_date = datetime.fromisoformat(entry.published.replace('Z', '+00:00'))
                    except:
                        pub_date = None
            
            entries.append({
                "title": entry.get('title', ''),
                "url": entry.get('link', ''),
                "content": entry.get('summary', ''),
                "source": source_info['name'],
                "language": source_info['language'],
                "categories": source_info['categories'],
                "timestamp": pub_date.isoformat() if pub_date else None,
                "feed_type": "rss"
            })
            
        return entries
    
    async def fetch_all_priority_sources(self) -> List[Dict]:
        """Fetch and process all priority RSS sources."""
        all_entries = []
        
        for source in SOURCE_CONFIG['priority_sources']:
            print(f"Fetching RSS feed from {source['name']}...")
            feed = await self.fetch_feed(source['feed_url'])
            entries = self.process_feed_entries(feed, source)
            all_entries.extend(entries)
            print(f"Retrieved {len(entries)} entries from {source['name']}")
            
        # Remove duplicates based on URL
        seen_urls = set()
        unique_entries = []
        for entry in all_entries:
            if entry["url"] not in seen_urls:
                seen_urls.add(entry["url"])
                unique_entries.append(entry)
                
        return unique_entries
    
    async def close(self):
        """Close HTTP client."""
        await self.client.aclose()

# Example usage with timeout
async def main_async():
    parser = RSSFeedParser()
    try:
        entries = await asyncio.wait_for(parser.fetch_all_priority_sources(), timeout=30.0)
        print(f"\nTotal unique entries: {len(entries)}")
        for entry in entries[:3]:  # Show first 3
            print(f"- {entry['title']} ({entry['source']})")
    except asyncio.TimeoutError:
        print("Timeout while fetching RSS feeds")
    finally:
        await parser.close()

# Example usage
if __name__ == "__main__":
    def main():
        loop = asyncio.new_event_loop()
        try:
            loop.run_until_complete(main_async())
        except KeyboardInterrupt:
            print("Operation cancelled by user")
        finally:
            loop.close()
        
    main()