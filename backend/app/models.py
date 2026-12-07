from datetime import datetime

from sqlalchemy import (CheckConstraint, DateTime, ForeignKey, String, Text,
                        UniqueConstraint, func)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Kategori(Base):
    __tablename__ = "kategori"

    id: Mapped[int] = mapped_column(primary_key=True)
    nama: Mapped[str] = mapped_column(String(50), unique=True)

    items: Mapped[list["Item"]] = relationship(back_populates="kategori")


class Item(Base):
    __tablename__ = "item"
    __table_args__ = (
        UniqueConstraint("judul", "alamat"),
        CheckConstraint("harga_rata_rata >= 0"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    kategori_id: Mapped[int] = mapped_column(
        ForeignKey("kategori.id", ondelete="RESTRICT")
    )
    judul: Mapped[str] = mapped_column(String(100))
    alamat: Mapped[str] = mapped_column(Text)
    harga_rata_rata: Mapped[int]
    jam_buka: Mapped[str] = mapped_column(String(30))
    dibuat_pada: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )

    kategori: Mapped[Kategori] = relationship(back_populates="items")