import asyncio
import json
import logging
from redis_client.client import redis_client
from redis_client.publisher import CHANNEL_PREFIX
from webSocket.manager import manager

logger = logging.getLogger(__name__)

async def subscribe_market_data():
    while True:
        pubsub = redis_client.pubsub()
        try:
            await pubsub.psubscribe(f"{CHANNEL_PREFIX}:*")
            logger.info("Subscribed to market data")

            async for message in pubsub.listen():
                if message["type"] == "pmessage":
                    await manager.broadcast(json.loads(message["data"]))

        except asyncio.CancelledError:
            raise
        except Exception as e:
            logger.warning("Redis subscriber error, retrying in 2s: %s", e)
            await asyncio.sleep(2)
        finally:
            try:
                await pubsub.aclose()   # needs redis>=5.0.1
            except Exception:
                pass