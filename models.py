from sqlalchemy.orm import declarative_base, Mapped, mapped_column
from sqlalchemy import String, Integer, Boolean, DateTime, UniqueConstraint
from datetime import datetime

Base = declarative_base()

class UserPrefs(Base):
    __tablename__ = "user_prefs"
    user_id: Mapped[int] = mapped_column(primary_key=True)
    city: Mapped[str | None] = mapped_column(String(120))
    address_contains: Mapped[str | None] = mapped_column(String(255))
    price_min: Mapped[int | None] = mapped_column(Integer)
    price_max: Mapped[int | None] = mapped_column(Integer)
    rooms_min: Mapped[float | None] = mapped_column()
    rooms_max: Mapped[float | None] = mapped_column()
    brokerage: Mapped[str | None] = mapped_column(String(16))  # "with" | "without" | "any"
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class Listing(Base):
    __tablename__ = "listings"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    source: Mapped[str] = mapped_column(String(50))  # e.g., "yad2"
    external_id: Mapped[str] = mapped_column(String(100))
    url: Mapped[str] = mapped_column(String(500))
    title: Mapped[str | None] = mapped_column(String(300))
    city: Mapped[str | None] = mapped_column(String(120))
    address: Mapped[str | None] = mapped_column(String(200))
    price: Mapped[int | None] = mapped_column(Integer)
    rooms: Mapped[float | None] = mapped_column()
    brokerage: Mapped[bool | None] = mapped_column(Boolean)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    __table_args__ = (UniqueConstraint("source", "external_id", name="uix_source_external"),)

class SentLog(Base):
    __tablename__ = "sent_log"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer)
    listing_source: Mapped[str] = mapped_column(String(50))
    listing_external_id: Mapped[str] = mapped_column(String(100))
    sent_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
