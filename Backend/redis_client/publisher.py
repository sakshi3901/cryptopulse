import json
from redis_client.client import redis_client

CHANNEL_PREFIX = "market_data"

def channel_for(symbol: str) -> str:
    return f"{CHANNEL_PREFIX}:{symbol}"

async def publish_market_data(data: dict):
    symbol = data["symbol"]
    payload = json.dumps(data)

    async with redis_client.pipeline(transaction=False) as pipe:
        pipe.publish(channel_for(symbol), payload)
        pipe.set(f"last:{symbol}", payload, ex=300)   # latest tick, expires in 5 min
        await pipe.execute()