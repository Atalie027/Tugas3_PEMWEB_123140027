from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import engine
from app.models import Kategori

NAMA = ["Makanan Berat", "Minuman", "Camilan", "Kopi dan Kafe"]

with Session(engine) as db:
    for nama in NAMA:
        if db.scalar(select(Kategori).where(Kategori.nama == nama)) is None:
            db.add(Kategori(nama=nama))
    db.commit()
    print("Kategori:", list(db.scalars(select(Kategori.nama))))