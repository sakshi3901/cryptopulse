from fastapi import WebSocket
import threading
import asyncio

SEND_TIMEOUT = 2 # seconds

class ConnectionManager:
    def __init__(self):
        self.active_connections = {}
        self.lock = threading.Lock()

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        with self.lock:
            self.active_connections[websocket] = None

    def subscribe(self, websocket: WebSocket, symbol: str):
            with self.lock:
                if websocket in self.active_connections:
                    self.active_connections[websocket] = symbol       

    def disconnect(self, websocket: WebSocket):
        with self.lock:
            if websocket in self.active_connections:
                del self.active_connections[websocket]

    async def broadcast(self, data: dict):
        symbol = data["symbol"]

        with self.lock:
            targets = [
                ws for ws, sub in self.active_connections.items() if sub == symbol
            ]
        if not targets:
            return

        results = await asyncio.gather(
            *(asyncio.wait_for(ws.send_json(data), SEND_TIMEOUT) for ws in targets),
            return_exceptions=True,
        )

        for ws, result in zip(targets, results):
            if isinstance(result, Exception):
                self.disconnect(ws)


manager = ConnectionManager()
