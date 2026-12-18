import os
from datetime import datetime
from sqlalchemy import create_engine, String, Float, DateTime, Boolean, Integer, Index
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

class Base(DeclarativeBase):
    pass

class PriceSnapshot(Base):
    __tablename__ = "price_snapshots"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    captured_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    show_date: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    city: Mapped[str] = mapped_column(String(100), default="Indore", index=True)
    theatre: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    movie: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    showtime: Mapped[str] = mapped_column(String(5), nullable=False)
    ticket_price_inr: Mapped[float] = mapped_column(Float, nullable=False)
    occupancy_pct: Mapped[float | None] = mapped_column(Float, nullable=True)
    format: Mapped[str] = mapped_column(String(30), default="2D")
    seat_class: Mapped[str] = mapped_column(String(50), default="Regular")
    platform: Mapped[str] = mapped_column(String(100), default="manual")
    fees_included: Mapped[bool] = mapped_column(Boolean, default=False)

Index("ix_session_capture", PriceSnapshot.city, PriceSnapshot.theatre, PriceSnapshot.movie, PriceSnapshot.show_date, PriceSnapshot.showtime, PriceSnapshot.captured_at)

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./movieintel.db")
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, pool_pre_ping=True, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

def init_db():
    Base.metadata.create_all(bind=engine)
