CREATE TABLE kategori (
  id SERIAL PRIMARY KEY,
  nama VARCHAR(50) UNIQUE NOT NULL
);

CREATE TABLE item (
  id SERIAL PRIMARY KEY,
  kategori_id INT NOT NULL REFERENCES kategori(id) ON DELETE RESTRICT,
  judul VARCHAR(100) NOT NULL,
  alamat TEXT NOT NULL,
  harga_rata_rata INT NOT NULL CHECK (harga_rata_rata >= 0),
  jam_buka VARCHAR(30) NOT NULL,
  dibuat_pada TIMESTAMP NOT NULL DEFAULT NOW(),
  UNIQUE (judul, alamat)
);

INSERT INTO kategori (nama) VALUES
  ('Makanan Berat'), ('Minuman'), ('Camilan'), ('Kopi dan Kafe');