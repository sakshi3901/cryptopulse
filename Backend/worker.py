import asyncio
import logging
import threading
from databases.connection import Base, engine
import models.candleModel  # noqa: F401  (registers the table)
from webSocket.delta import start_websocket

logging.basicConfig(level=logging.INFO)

async def main():
    loop = asyncio.get_running_loop()
    threading.Thread(target=start_websocket, args=(loop,), daemon=True).start()
    await asyncio.Event().wait()   # keep the process alive

if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    asyncio.run(main())