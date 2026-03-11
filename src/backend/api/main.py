from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
import json
import os
import sys

# Add the current directory to the path to allow imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import data sources
from data_sources import get_news_articles, get_crypto_prices

app = FastAPI(title="Web3 Information Aggregator API")

# Configure CORS for frontend development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vite dev server default port
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "Web3 Information Aggregator API"}

@app.get("/api/news")
async def get_news(
    sources: Optional[List[str]] = Query(None),
    limit: int = 50
):
    """
    Get news articles from configured sources.
    
    Args:
        sources: List of source names to filter by (e.g., ["律动 (The Block)", "CoinDesk"])
        limit: Maximum number of articles to return
        
    Returns:
        List of news articles with standardized format
    """
    articles = await get_news_articles()
    
    # Filter by sources if specified
    if sources:
        filtered_articles = []
        for article in articles:
            if article["source"] in sources:
                filtered_articles.append(article)
        articles = filtered_articles
    
    # Limit results
    return articles[:limit]

@app.get("/api/prices")
async def get_prices():
    """
    Get current cryptocurrency prices.
    
    Returns:
        Dictionary with BTC and ETH prices
    """
    return await get_crypto_prices()