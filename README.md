# Canteen Camp - Backend (Python + Flask)

Backend aplikasi manajemen kantin. Frontend berupa HTML/CSS/JS yang ditaruh di folder `frontend/`
dan berbicara dengan backend lewat JSON (`fetch`).

## Cara menjalankan

```bash
python -m venv venv
venv\Scripts\activate          # Windows   (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
python app.py                  # buka http://127.0.0.1:5000
```

Database SQLite (`data/canteen_camp.db`) dan data awal dibuat otomatis saat pertama jalan.
Akun awal: **admin / admin123** dan **kasir1 / kasir123** (segera ganti password).

Menjalankan tes: `python -m unittest discover -s tests -t .`

## Struktur dan penerapan OOP

```
app.py              perakit aplikasi (membuat DAO + controller + route)
models/             Model: User (abstract) -> Admin/Kasir, Produk, Kategori,
                    Keranjang, Pembayaran, DetailTransaksi, Transaksi, RiwayatStok
dao/                BaseDAO[T, ID] (Generic) -> interface per entitas -> implementasi (DAOImpl)
controllers/        Controller per fitur + route HTTP
util/               KoneksiDB (Singleton), StrukWriter (file handling), auth, validasi
database/           schema.sql dan data awal
frontend/           HTML/CSS/JS (dikerjakan anggota frontend)
tests/              31 tes otomatis
```

| Konsep | Lokasi |
|---|---|
| Inheritance + Abstraction + Polymorphism | `models/user.py` (`User` abstrak, `get_hak_akses()` di `Admin`/`Kasir`) |
| Encapsulation | atribut `_privat` + `@property` + validasi di setter (`models/produk.py`) |
| Interface + Generics | `dao/base_dao.py`, `dao/produk_dao.py` (`ProdukDAO(BaseDAO[Produk, int])`) |
| Singleton | `util/koneksi_db.py` |
| MVC + DAO | HTML (View) -> `controllers/` -> `dao/` -> `KoneksiDB` |
| File handling | `util/struk_writer.py` (tulis struk `.txt`) |
| Exception handling | `util/errors.py`, handler di `app.py`, `try/except OSError` di checkout |
| Commit / rollback | `KoneksiDB.transaction()` dipakai `TransaksiDAOImpl.insert()` |

## API

Semua respons JSON. Error berbentuk `{"error": "pesan"}` dengan kode 400/401/403/404/409.
Login memakai cookie sesi, jadi **halaman HTML harus disajikan oleh server yang sama** (folder
`frontend/`) agar cookie otomatis terkirim. Uang adalah bilangan bulat rupiah.

| Method | Alamat | Akses | Keterangan |
|---|---|---|---|
| POST | `/api/login` | publik | `{username, password}` |
| POST | `/api/logout` | login | |
| GET | `/api/me` | login | data pengguna + daftar `menu` yang boleh diakses |
| GET | `/api/dashboard` | login | `jumlah_produk`, `transaksi_hari_ini`, `pendapatan_hari_ini` |
| GET | `/api/kategori` | login | |
| POST / PUT / DELETE | `/api/kategori[/id]` | Admin | `{nama_kategori}` |
| GET | `/api/produk?cari=` | login | cari lewat nama atau kode |
| GET | `/api/produk/<id>` | login | |
| POST / PUT / DELETE | `/api/produk[/id]` | Admin | `{kode_produk, nama_produk, id_kategori, harga, stok}` |
| POST | `/api/stok` | Admin | MASUK: `{id_produk, jenis:"MASUK", jumlah, keterangan}`; PENYESUAIAN: `{id_produk, jenis:"PENYESUAIAN", stok_baru, keterangan}` |
| GET | `/api/stok/riwayat?id_produk=` | Admin | |
| POST | `/api/transaksi` | login | `{items:[{id_produk, jumlah}], metode:"TUNAI"\|"QRIS"\|"TRANSFER", bayar}` -> transaksi + teks `struk` |
| GET | `/api/transaksi` | login | Admin: semua; Kasir: milik sendiri |
| GET | `/api/transaksi/<id>` | login | beserta `detail` |
| GET | `/api/transaksi/<id>/struk` | login | unduh struk `.txt` |
| GET | `/api/laporan` | Admin | total + rincian per metode |
| GET / POST / PUT / DELETE | `/api/pengguna[/id]` | Admin | `{username, password, nama_lengkap, role}`; `status` 0 = nonaktif |

Keranjang dikelola di JavaScript (browser) dan dikirim sekaligus saat bayar.
Untuk `TUNAI`, `bayar` wajib diisi. Untuk `QRIS`/`TRANSFER`, `bayar` diabaikan (dianggap pas).

Contoh dari JavaScript:

```js
const r = await fetch("/api/transaksi", {
  method: "POST",
  headers: {"Content-Type": "application/json"},
  body: JSON.stringify({items: [{id_produk: 1, jumlah: 2}], metode: "TUNAI", bayar: 50000})
});
const data = await r.json();
if (!r.ok) alert(data.error); else console.log(data.struk);
```

## Catatan

- Database memakai SQLite (nol instalasi). Beralih ke MySQL hanya perlu mengubah `util/koneksi_db.py`
  dan tanda `?` pada SQL di `dao/` menjadi `%s`.
- Ganti `SECRET_KEY` di `config.py` (atau env `CANTEEN_SECRET`) sebelum dipakai sungguhan.
