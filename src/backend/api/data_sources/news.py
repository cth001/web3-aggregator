import asyncio
import subprocess
import json
from typing import List, Dict
import re

async def get_news_articles() -> List[Dict]:
    """
    Fetch news articles using blogwatcher CLI.
    
    Returns:
        List of news articles with standardized format
    """
    try:
        # Run blogwatcher articles command
        result = subprocess.run(
            ['blogwatcher', 'articles'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
            timeout=30
        )
        
        if result.returncode != 0:
            print(f"Error running blogwatcher: {result.stderr}")
            return []
            
        # Parse blogwatcher output
        articles = parse_blogwatcher_output(result.stdout)
        return articles
        
    except Exception as e:
        print(f"Error fetching news articles: {e}")
        return []

def parse_blogwatcher_output(output: str) -> List[Dict]:
    """
    Parse blogwatcher CLI output into structured data.
    
    Args:
        output: Raw output from blogwatcher articles command
        
    Returns:
        List of parsed articles
    """
    articles = []
    lines = output.split('\n')
    
    current_article = {}
    in_article = False
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # Check for article ID line (starts with [number])
        if line.startswith('[') and ']' in line and '[new]' in line:
            # Extract article ID
            id_match = re.match(r'\[(\d+)\]', line)
            if id_match:
                if current_article:
                    articles.append(current_article)
                current_article = {'id': id_match.group(1)}
                in_article = True
                # Extract title (everything after the ID and [new])
                title_part = line.split(']', 2)
                if len(title_part) > 2:
                    current_article['title'] = title_part[2].strip()
                continue
                
        elif in_article and 'Blog:' in line:
            current_article['source'] = line.replace('Blog:', '').strip()
        elif in_article and 'URL:' in line:
            current_article['url'] = line.replace('URL:', '').strip()
        elif in_article and 'Published:' in line:
            current_article['timestamp'] = line.replace('Published:', '').strip()
            # End of current article
            articles.append(current_article)
            current_article = {}
            in_article = False
            
    return articles

# For testing purposes
if __name__ == "__main__":
    import asyncio
    def test():
        loop = asyncio.new_event_loop()
        articles = loop.run_until_complete(get_news_articles())
        print(f"Retrieved {len(articles)} articles")
        for article in articles[:3]:
            print(f"- {article.get('title', 'No title')} ({article.get('source', 'Unknown source')})")
        loop.close()
    
    test()