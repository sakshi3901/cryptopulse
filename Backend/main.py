import os
import threading
import asyncio
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers.login import router as login_router
from routers.liveData import router as live_data_router
from webSocket.delta import start_websocket
from services.cryptoData import CandleData
from databases.connection import Base, engine
from redis_client.subscriber import subscribe_market_data
from apscheduler.schedulers.background import BackgroundScheduler
from services.candleService import delete_old_candles
from databases.connection import SessionLocal

app = FastAPI()
origins = [
    "http://localhost",
    "http://localhost:3000",
    "https://cryptopulse-lemon-delta.vercel.app"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(login_router, prefix='/auth')
app.include_router(live_data_router, prefix="/live")

# Create the Postgresql Tables
Base.metadata.create_all(
    bind=engine
)

@app.get('/')
def read_root():
    return {"message": "Backend is working"}

@app.on_event("startup")
async def startup_event():
    app.state.subscriber_task = asyncio.create_task(subscribe_market_data())

    # Local dev only: run ingestion inside the API process.
    # In production, run worker.py as a separate service instead.
    if os.getenv("RUN_INGESTION", "false").lower() == "true":
        from webSocket.delta import start_websocket
        loop = asyncio.get_running_loop()
        threading.Thread(target=start_websocket, args=(loop,), daemon=True).start()

# Clear the DB
scheduler = BackgroundScheduler(timezone="Asia/Kolkata")
scheduler.add_job(
    delete_old_candles,
    trigger="cron",
    hour=2,
    minute=0,
    args=[SessionLocal],
    id="delete_old_candles",
    replace_existing=True
)

scheduler.start()