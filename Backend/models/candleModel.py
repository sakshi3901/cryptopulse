from sqlalchemy import Column, Integer, String, Numeric, BigInteger, UniqueConstraint, Index
from databases.connection import Base

class Candle(Base):
    __tablename__ = "candles"
    __table_args__ = (
        UniqueConstraint("symbol", "timeframe", "candle_time", name="uq_candle"),
        Index("ix_candles_time", "candle_time"),
    )

    id = Column(Integer, primary_key = True)
    symbol = Column(String)
    timeframe = Column(String)
    candle_time = Column(BigInteger)
    open = Column(Numeric)
    high = Column(Numeric)
    low = Column(Numeric)
    close = Column(Numeric)
    volume = Column(Numeric)