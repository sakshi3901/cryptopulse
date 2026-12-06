import websocket
import json
from webSocket.manager import manager
import asyncio
from services.candleService import save_candle
from redis_client.publisher import publish_market_data
import time
import logging

# production websocket base url
WEBSOCKET_URL = "wss://socket.india.delta.exchange"
candles = {}
logger = logging.getLogger(__name__)

def on_error(ws, error):
    print(f"Socket Error: {error}")

def on_close(ws, close_status_code, close_msg):
    print(f"Socket closed with status: {close_status_code} and message: {close_msg}")


def on_open(ws):
  print(f"Socket opened")
  subscribe(ws, "candlestick_1m", ["BTCUSD"])


def subscribe(ws, channel, symbols):
    payload = {
        "type": "subscribe",
        "payload": {"channels": [{"name": channel, "symbols": symbols}]},
    }
    ws.send(json.dumps(payload))

def _log_publish_result(future):
    try:
        future.result()
    except Exception as e:
        logger.error("Publish to Redis failed: %s", e)
        
def on_message(ws, message, loop):
    try:
        data = json.loads(message)
    except json.JSONDecodeError:
        return

    if "symbol" not in data:      # subscription acks, heartbeats, etc.
        return

    save_candle(data)

    future = asyncio.run_coroutine_threadsafe(publish_market_data(data), loop)
    future.add_done_callback(_log_publish_result)

def start_websocket(loop):
  while True:
    ws = websocket.WebSocketApp(WEBSOCKET_URL, on_message=lambda ws, msg: on_message(ws, msg, loop), on_error=on_error, on_close=on_close)
    ws.on_open = on_open
    started = time.time()
    ws.run_forever(ping_interval = 20, ping_timeout = 10) # runs indefinitely

    if time.time() - started > 60:   # connection was healthy, reset backoff
        delay = 1
    logger.warning("Reconnecting in %ss", delay)
    time.sleep(delay)
    delay = min(delay * 2, 60)
  