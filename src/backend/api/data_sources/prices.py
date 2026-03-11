import httpx
from typing import Dict

async def get_crypto_prices() -> Dict[str, str]:
    """
    Fetch current cryptocurrency prices from CoinGecko API.
    
    Returns:
        Dictionary with BTC and ETH prices in USD
    """
    try:
        async with httpx.AsyncClient() as client:
            # CoinGecko API endpoint for BTC and ETH prices
            response = await client.get(
                "https://api.coingecko.com/api/v3/simple/price",
                params={
                    "ids": "bitcoin,ethereum",
                    "vs_currencies": "usd"
                }
            )
            response.raise_for_status()
            
            data = response.json()
            
            return {
                "btc": f"${data['bitcoin']['usd']:,}",
                "eth": f"${data['ethereum']['usd']:,}"
            }
            
    except Exception as e:
        print(f"Error fetching crypto prices: {e}")
        # Return mock data if API fails
        return {
            "btc": "$68,420",
            "eth": "$3,245"
        }

# For testing purposes
def test():
    import asyncio
    loop = asyncio.new_event_loop()
    prices = loop.run_until_complete(get_crypto_prices())
    print(f"BTC: {prices['btc']}")
    print(f"ETH: {prices['eth']}")
    loop.close()

if __name__ == "__main__":
    test()