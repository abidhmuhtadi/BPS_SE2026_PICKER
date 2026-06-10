#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_kb.py — Ekstrak & potong (chunk) dokumen SE2026 menjadi knowledge_base.json
================================================================================
Cara pakai:
  1. Taruh SEMUA file materi (PDF / .txt) ke dalam folder ./sumber_teks
     (boleh copy langsung dari folder Drive "Materi Pelatihan Petugas SE2026").
  2. Untuk PDF, pasang dulu: pip install pymupdf
  3. Jalankan:  python build_kb.py
  4. Hasil: knowledge_base.json  -> dipakai oleh index.html (appnya).

Catatan:
  - File gambar/slide (Bahan Tayang) tetap diekstrak teksnya selama PDF
    punya text layer (umumnya hasil export PowerPoint punya). Kalau hasilnya
    kosong, berarti slide itu citra murni -> butuh OCR (di luar cakupan skrip ini).
  - KBLI yang sangat besar bisa di-EXCLUDE dulu (lihat bawah) kalau first-run
    embedding terasa berat, lalu dimasukkan belakangan.
"""

import os, re, sys, json, glob, hashlib

# ----------------------- KONFIGURASI -----------------------
SOURCE_DIR   = "sumber_teks"        # folder berisi PDF/TXT
OUTPUT       = "knowledge_base.json"
CHUNK_CHARS  = 1000                 # ukuran target tiap potongan (karakter)
OVERLAP      = 150                  # tumpang-tindih antarpotongan (karakter)
INCLUDE      = []                   # mis: ["Kasus Batas","Tanggapan"]  (kosong = semua)
EXCLUDE      = []                   # mis: ["08 KBLI"]  -> lewati file KBLI yang besar
MIN_CHARS    = 40                   # buang potongan terlalu pendek
# -----------------------------------------------------------


def extract_pdf(path):
    try:
        import fitz  # PyMuPDF
    except ImportError:
        sys.exit("[!] PyMuPDF belum terpasang. Jalankan dulu:  pip install pymupdf")
    out = []
    doc = fitz.open(path)
    for i, page in enumerate(doc):
        t = page.get_text("text")
        if t and t.strip():
            out.append((i + 1, t))
    doc.close()
    return out


def extract_txt(path):
    with open(path, encoding="utf-8", errors="ignore") as f:
        return [(1, f.read())]


def clean(t):
    t = t.replace("\r", "\n")
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip()


def chunk_text(text):
    """Pack paragraf jadi potongan ~CHUNK_CHARS, pecah di batas paragraf bila bisa."""
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks, cur = [], ""
    for p in paras:
        if len(cur) + len(p) + 2 <= CHUNK_CHARS:
            cur = (cur + "\n\n" + p).strip()
        else:
            if cur:
                chunks.append(cur)
            if len(p) <= CHUNK_CHARS:
                cur = p
            else:  # paragraf kepanjangan -> pecah keras dengan overlap
                s = 0
                while s < len(p):
                    chunks.append(p[s:s + CHUNK_CHARS])
                    s += CHUNK_CHARS - OVERLAP
                cur = ""
    if cur:
        chunks.append(cur)
    return chunks


def main():
    files = sorted(glob.glob(os.path.join(SOURCE_DIR, "*")))
    if not files:
        sys.exit(f"[!] Folder '{SOURCE_DIR}' kosong. Taruh PDF/TXT-mu di situ dulu.")

    kb, stats = [], []
    for path in files:
        name = os.path.basename(path)
        ext = name.lower().rsplit(".", 1)[-1] if "." in name else ""
        if INCLUDE and not any(s.lower() in name.lower() for s in INCLUDE):
            continue
        if any(s.lower() in name.lower() for s in EXCLUDE):
            continue

        if ext == "pdf":
            pages = extract_pdf(path)
        elif ext in ("txt", "md"):
            pages = extract_txt(path)
        else:
            continue

        n = 0
        for pageno, raw in pages:
            for ch in chunk_text(clean(raw)):
                if len(ch) < MIN_CHARS:
                    continue
                cid = hashlib.md5(f"{name}{pageno}{ch[:60]}".encode()).hexdigest()[:12]
                kb.append({"id": cid, "sumber": name, "hal": pageno, "teks": ch})
                n += 1
        stats.append((name, len(pages), n))

    with open(OUTPUT, "w", encoding="utf-8") as f:
        json.dump({"versi": 1, "chunks": kb}, f, ensure_ascii=False)

    total = sum(len(c["teks"]) for c in kb)
    print(f"\nSelesai -> {OUTPUT}\n")
    print(f"{'File':48} {'Hal':>5} {'Chunk':>7}")
    print("-" * 64)
    for nme, p, c in stats:
        print(f"{nme[:46]:48} {p:>5} {c:>7}")
    print("-" * 64)
    print(f"TOTAL: {len(kb)} chunk | ~{total:,} karakter | ~{total//4:,} token (kasar)")
    print("\nFirst-run di app akan meng-embed semua chunk sekali, lalu di-cache di browser.")


if __name__ == "__main__":
    main()
