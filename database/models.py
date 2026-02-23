import datetime
from typing import List, Optional
from sqlalchemy import BigInteger, String, Boolean, Integer, JSON, ForeignKey, DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    username: Mapped[Optional[str]] = mapped_column(String(255))
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    status: Mapped[str] = mapped_column(String(50), default='active')

    profiles: Mapped[List["SearchProfile"]] = relationship(back_populates="user", cascade="all, delete-orphan")

class SearchProfile(Base):
    __tablename__ = 'search_profiles'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'))
    deal_type: Mapped[str] = mapped_column(String(50))
    city: Mapped[str] = mapped_column(String(100))
    filters: Mapped[dict] = mapped_column(JSON)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    user: Mapped["User"] = relationship(back_populates="profiles")

class Listing(Base):
    __tablename__ = 'listings'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    external_id: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    source: Mapped[str] = mapped_column(String(50))
    city: Mapped[str] = mapped_column(String(100))
    price: Mapped[int] = mapped_column(Integer)
    rooms: Mapped[str] = mapped_column(String(50))
    area: Mapped[Optional[float]] = mapped_column()
    address: Mapped[str] = mapped_column(String(500))
    lat: Mapped[Optional[float]] = mapped_column()
    lon: Mapped[Optional[float]] = mapped_column()
    photo_url: Mapped[Optional[str]] = mapped_column(String(1000))
    url: Mapped[str] = mapped_column(String(1000))
    hash_signature: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
