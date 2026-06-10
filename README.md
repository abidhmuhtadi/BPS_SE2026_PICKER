# Asisten Keputusan Petugas SE2026

App lokal untuk membantu petugas Sensus Ekonomi 2026 memilih **kode KBLI/kategori, alur kuesioner, status pencatatan keluarga, dan penanganan kasus batas** — jawaban di-*ground* ke materi resmi SE2026 (tidak mengarang), dengan rujukan sumber dan tingkat keyakinan.

## Isi paket
- `index.html` — aplikasinya (buka di browser, tanpa instalasi).
- `build_kb.py` — ekstrak + potong semua PDF/teks materi jadi `knowledge_base.json`.
- `knowledge_base.json` — basis pengetahuan **seed** (2 dokumen inti: Kasus Batas + tabel kasus keluarga).
- `sumber_teks/` — teks sumber untuk seed.

## Cara pakai cepat (langsung jalan)
1. Ambil **Gemini API key** gratis di https://aistudio.google.com/apikey
2. Buka `index.html` (klik dua kali).
3. Tempel API key → **Simpan** (app akan meng-embed KB sekali, lalu di-cache).
4. Klik **Index ulang** tidak perlu kecuali KB diganti.
5. Muat `knowledge_base.json` lewat tombol file (atau biarkan pakai KB demo dulu).
6. Tulis kasus lapangan → **Tanyakan**.

> Catatan: membuka via `file://` membuat tombol "Muat file" jadi jalur paling andal. Kalau mau auto-muat `knowledge_base.json`, jalankan server lokal di folder ini: `python -m http.server 8000` lalu buka `http://localhost:8000`.

## Membangun KB LENGKAP (semua materi, termasuk KBLI & Buku 4)
1. Copy semua PDF dari folder Drive "Materi Pelatihan Petugas SE2026" ke `sumber_teks/`.
2. Pasang pengekstrak PDF: `pip install pymupdf`
3. Jalankan: `python build_kb.py`
4. File `knowledge_base.json` ter-update → muat lagi di app, lalu **Index ulang**.

Tips:
- KBLI (56 MB) menghasilkan banyak potongan → first-run embedding lebih lama (sekali saja). Kalau mau bertahap, isi `EXCLUDE = ["08 KBLI"]` di `build_kb.py`, masukkan belakangan.
- Slide (Bahan Tayang) ikut terekstrak selama PDF punya *text layer*. Kalau hasil potongannya kosong, slide itu citra murni dan butuh OCR (belum dicakup skrip ini).

## Arsitektur (kenapa begini)
- **RAG, bukan "training".** API gratis tidak melatih model. Akurasi datang dari: dokumen dipotong → pertanyaan dicocokkan ke potongan paling relevan (embedding + cosine di browser) → hanya potongan itu yang dikirim ke Gemini Flash dengan instruksi ketat "jawab hanya dari sumber + sebut rujukan".
- **Target < 5 detik** tercapai karena tiap query hanya mengirim ±8 potongan kecil, bukan seluruh dokumen.
- **Cache**: vektor embedding disimpan di IndexedDB browser; embedding hanya jalan sekali per versi KB.

## Batasan & catatan jujur
- **Pemakaian pribadi/lokal saja.** API key tersimpan di browser dan terlihat di sisi klien — jangan unggah app ini ke web publik dengan key di dalamnya. Kalau nanti mau dibagikan ke banyak petugas, perlu backend proxy untuk menyembunyikan key.
- **Privasi free tier**: pada Gemini free tier, Google dapat memakai prompt untuk melatih model. Materi SE2026-mu sudah dikonfirmasi aman untuk ini; kalau berubah jadi sensitif, pindah ke tier berbayar (tidak dipakai training) atau model lokal.
- **Selalu verifikasi.** Asisten ini alat bantu, bukan pengganti pedoman resmi. Jawaban "keyakinan rendah" + daftar "probing" artinya info belum cukup — tanyakan dulu ke responden / cek pedoman.
- **Warna BPS** di app masih perkiraan (biru–hijau–oranye). Ganti variabel `--blue/--green/--orange` di `index.html` kalau sudah ada hex resmi SE2026 (kemungkinan ada di slide Bahan Tayang).
