# backend/app/db/models.py
from __future__ import annotations
from typing import Optional
from sqlalchemy import (
    Column, Integer, BigInteger, String, Date, Float, JSON, ForeignKey, UniqueConstraint
)
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.ext.asyncio import async_sessionmaker
from app.config import settings

Base = declarative_base()

class Station(Base):
    __tablename__ = "stations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    timezone = Column(String, nullable=True)

    daily_obs = relationship("DailyObs", back_populates="station", cascade="all, delete-orphan")
    climatology = relationship("MonthlyClimatology", back_populates="station", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Station id={self.id} name={self.name} lat={self.latitude} lon={self.longitude}>"

class DailyObs(Base):
    __tablename__ = "daily_obs"
    __table_args__ = (UniqueConstraint("station_id", "obs_date", name="uix_station_date"),)

    id = Column(BigInteger, primary_key=True)
    station_id = Column(Integer, ForeignKey("stations.id", ondelete="CASCADE"), nullable=False, index=True)
    obs_date = Column(Date, nullable=False, index=True)
    t2m = Column(Float, nullable=True)
    prectot = Column(Float, nullable=True)
    other = Column(JSON, nullable=True)

    station = relationship("Station", back_populates="daily_obs")

    def __repr__(self):
        return f"<DailyObs station_id={self.station_id} date={self.obs_date} t2m={self.t2m}>"

class MonthlyClimatology(Base):
    __tablename__ = "monthly_climatology"
    __table_args__ = (UniqueConstraint("station_id", "month", "variable", name="uix_station_month_var"),)

    id = Column(Integer, primary_key=True)
    station_id = Column(Integer, ForeignKey("stations.id", ondelete="CASCADE"), nullable=False, index=True)
    month = Column(Integer, nullable=False)  # 1..12
    variable = Column(String, nullable=False)
    value = Column(Float, nullable=False)

    station = relationship("Station", back_populates="climatology")

    def __repr__(self):
        return f"<MonthlyClimatology station_id={self.station_id} month={self.month} var={self.variable} value={self.value}>"

# --- Async engine & session helpers (SQLAlchemy) ---
# This uses an async DB URL like: postgresql+asyncpg://user:pass@host:5432/dbname
# If your DATABASE_URL is plain "postgresql://..." you can change to
# "postgresql+asyncpg://..." or set a separate ASYNC_DATABASE_URL env var.
ASYNC_DATABASE_URL = settings.DATABASE_URL
if ASYNC_DATABASE_URL.startswith("postgresql://"):
    # prefer the async driver
    ASYNC_DATABASE_URL = ASYNC_DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://", 1)

async_engine = create_async_engine(ASYNC_DATABASE_URL, echo=False, future=True)
AsyncSessionLocal = async_sessionmaker(bind=async_engine, expire_on_commit=False, class_=AsyncSession)

async def create_all_tables():
    """Run once (or at startup) to create tables using SQLAlchemy metadata."""
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
