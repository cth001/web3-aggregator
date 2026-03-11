#!/usr/bin/env python3
"""
BlogWatcher Integration for Web3 News Aggregator
Uses the blogwatcher CLI tool to fetch and manage news articles.
"""

import asyncio
import subprocess
import json
import re
from typing import List, Dict, Optional
from datetime import datetime

class BlogWatcherIntegration:
    def __init__(self):
        self.blogwatcher_path = "/home/linuxbrew/.linuxbrew/bin/blogwatcher"
        
    async def run_blogwatcher_command(self, command: List[str]) -> str:
        """Run a blogwatcher command and return output."""
        try:
            process = await asyncio.create_subprocess_exec(
                self.blogwatcher_path,
                *command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await process.communicate()
            
            if process.returncode != 0:
                print(f"BlogWatcher error: {stderr.decode()}")
                return ""
                
            return stdout.decode()
            
        except Exception as e:
            print(f"Error running blogwatcher command: {e}")
            return ""
    
    async def get_articles(self, limit: int = 50) -> List[Dict]:
        """
        Get articles from blogwatcher.
        
        Args:
            limit: Maximum number of articles to return
            
        Returns:
            List of articles in standardized format
        """
        # Get all articles (including read ones to have consistent data)
        output = await self.run_blogwatcher_command(["articles", "--all"])
        
        if not output:
            return []
            
        articles = self.parse_articles_output(output)
        
        # Return only the requested limit
        return articles[:limit]
    
    def parse_articles_output(self, output: str) -> List[Dict]:
        """Parse blogwatcher articles output into structured data."""
        articles = []
        lines = output.strip().split('\n')
        
        current_article = {}
        in_article_block = False
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Check if this is an article header line
            if line.startswith('[') and ']' in line and '[new]' in line or '[read]' in line:
                # Save previous article if exists
                if current_article:
                    articles.append(current_article.copy())
                    current_article = {}
                
                # Parse article header
                match = re.match(r'\[(\d+)\]\s*\[(\w+)\]\s*(.+)', line)
                if match:
                    current_article = {
                        "id": match.group(1),
                        "status": match.group(2),
                        "title": match.group(3).strip(),
                        "url": "",
                        "source": "",
                        "timestamp": None,
                        "content": ""
                    }
                    in_article_block = True
                continue
            
            # Parse article details
            if in_article_block and line.startswith('Blog:'):
                current_article["source"] = line.replace('Blog:', '').strip()
            elif in_article_block and line.startswith('URL:'):
                current_article["url"] = line.replace('URL:', '').strip()
            elif in_article_block and line.startswith('Published:'):
                date_str = line.replace('Published:', '').strip()
                try:
                    # Parse date like "2026-03-09"
                    date_obj = datetime.strptime(date_str, '%Y-%m-%d')
                    current_article["timestamp"] = date_obj.isoformat()
                except ValueError:
                    current_article["timestamp"] = None
        
        # Add the last article
        if current_article:
            articles.append(current_article)
            
        # Convert to standardized format expected by frontend
        standardized_articles = []
        for article in articles:
            standardized_articles.append({
                "title": article["title"],
                "url": article["url"],
                "content": article.get("content", ""),
                "source": article["source"],
                "language": "zh" if "律动" in article["source"] else "en",
                "categories": ["news", "web3"],
                "timestamp": article["timestamp"],
                "feed_type": "blogwatcher"
            })
            
        return standardized_articles
    
    async def scan_for_new_articles(self) -> int:
        """Scan for new articles and return count of new articles found."""
        output = await self.run_blogwatcher_command(["scan"])
        if not output:
            return 0
            
        # Parse the scan output to get new article count
        # Example: "Found 65 new article(s) total!"
        match = re.search(r'Found (\d+) new article\(s\) total!', output)
        if match:
            return int(match.group(1))
        return 0

# Test function
async def test_blogwatcher():
    bw = BlogWatcherIntegration()
    print("Testing BlogWatcher integration...")
    
    # Scan for new articles
    new_count = await bw.scan_for_new_articles()
    print(f"Found {new_count} new articles")
    
    # Get articles
    articles = await bw.get_articles(limit=5)
    print(f"Retrieved {len(articles)} articles")
    
    for article in articles:
        print(f"- {article['title']} ({article['source']})")

if __name__ == "__main__":
    asyncio.run(test_blogwatcher())