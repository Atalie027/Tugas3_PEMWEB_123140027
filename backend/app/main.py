from app.ai import Saran, SaranIn, saran_kategori

from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Item, Kategori

app = FastAPI(title="API Direktori Kuliner")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "https://atalie027.github.io"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DB = Annotated[Session, Depends(get_db)]


class ItemIn(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    judul: str = Field(min_length=3, max_length=100)
    kategori: str = Field(min_length=1, max_length=50)
    alamat: str = Field(min_length=3)
    harga_rata_rata: int = Field(ge=0)
    jam_buka: str = Field(min_length=1, max_length=30)


class ItemOut(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    id: int
    judul: str
    kategori: str
    alamat: str
    harga_rata_rata: int
    jam_buka: str


def ke_out(item: Item) -> ItemOut:
    return ItemOut(
        id=item.id,
        judul=item.judul,
        kategori=item.kategori.nama,
        alamat=item.alamat,
        harga_rata_rata=item.harga_rata_rata,
        jam_buka=item.jam_buka,
    )


def cari_kategori(db: Session, nama: str) -> Kategori:
    kat = db.scalar(select(Kategori).where(Kategori.nama == nama))
    if kat is None:
        raise HTTPException(status_code=422, detail=f"Kategori '{nama}' tidak dikenal")
    return kat


def cek_duplikat(db: Session, judul: str, alamat: str, kecuali_id: int | None = None):
    stmt = select(Item).where(Item.judul == judul, Item.alamat == alamat)
    ada = db.scalar(stmt)
    if ada is not None and ada.id != kecuali_id:
        raise HTTPException(status_code=409, detail="Tempat dengan judul dan alamat itu sudah ada")


@app.get("/kategori", response_model=list[str])
def daftar_kategori(db: DB):
    return list(db.scalars(select(Kategori.nama).order_by(Kategori.nama)))


@app.get("/item", response_model=list[ItemOut])
def daftar_item(db: DB):
    return [ke_out(i) for i in db.scalars(select(Item).order_by(Item.id))]


@app.get("/item/{item_id}", response_model=ItemOut)
def detail_item(item_id: int, db: DB):
    item = db.get(Item, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item tidak ditemukan")
    return ke_out(item)


@app.post("/item", status_code=201, response_model=ItemOut)
def tambah_item(data: ItemIn, db: DB):
    kat = cari_kategori(db, data.kategori)
    cek_duplikat(db, data.judul, data.alamat)
    item = Item(
        kategori_id=kat.id,
        judul=data.judul,
        alamat=data.alamat,
        harga_rata_rata=data.harga_rata_rata,
        jam_buka=data.jam_buka,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return ke_out(item)


@app.put("/item/{item_id}", response_model=ItemOut)
def ubah_item(item_id: int, data: ItemIn, db: DB):
    item = db.get(Item, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item tidak ditemukan")
    kat = cari_kategori(db, data.kategori)
    cek_duplikat(db, data.judul, data.alamat, kecuali_id=item_id)
    item.kategori_id = kat.id
    item.judul = data.judul
    item.alamat = data.alamat
    item.harga_rata_rata = data.harga_rata_rata
    item.jam_buka = data.jam_buka
    db.commit()
    db.refresh(item)
    return ke_out(item)


@app.delete("/item/{item_id}", status_code=204)
def hapus_item(item_id: int, db: DB):
    item = db.get(Item, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item tidak ditemukan")
    db.delete(item)
    db.commit()

@app.post("/saran-kategori", response_model=Saran)
async def endpoint_saran_kategori(data: SaranIn):
    return await saran_kategori(data)