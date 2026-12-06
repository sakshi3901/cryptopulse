import json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from fastapi.concurrency import run_in_threadpool
from webSocket.manager import manager
from services.cryptoData import CandleData
from redis_client.client import redis_client
from services.auth_service import verify_jwt, verify_ws_jwt

router = APIRouter()

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket, user=Depends(verify_ws_jwt)):
    print("WEBSOCKET AUTH SUCCESS:", user)
    await manager.connect(websocket)
    try:
        while True:
            message = await websocket.receive_json()
            if message.get("action") == "subscribe" and message.get("symbol"):
                symbol = message["symbol"]
                manager.subscribe(websocket, symbol)

                last = await redis_client.get(f"last:{symbol}")
                if last:
                    await websocket.send_text(last)   # instant first price
    except WebSocketDisconnect:
        pass
    except Exception:
        pass
    finally:
        manager.disconnect(websocket)

@router.get("/chart/{symbol}",dependencies=[Depends(verify_jwt)])
async def chart_data(symbol: str):
    key = f"chart:{symbol}"
    cached = await redis_client.get(key)
    if cached:
        return json.loads(cached)

    data = await run_in_threadpool(CandleData, symbol)
    await redis_client.set(key, json.dumps(data), ex=5)   # cache for 5 seconds
    return data