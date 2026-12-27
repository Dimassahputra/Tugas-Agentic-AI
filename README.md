# Tugas Machine Learning: Praktikum 1-3 Agentic AI (LibFlow AI)

Pengembangan dari source code rujukan dosen: https://github.com/kucingcoder/Agentic-AI (folder `libflow-ai`).

**Nama:** Dimas Sahputra  **NIM:** 24090016

## Teknologi
Python 3.11+, FastAPI, LangGraph, SDK OpenAI, Pydantic, SQLite, BM25, ReportLab, MCP, pytest.
Model: `openai/gpt-oss-120b` melalui **Groq** (modul memakai DeepSeek via SumoPod; diganti lewat `.env` tanpa mengubah kode koneksi).

## Menjalankan (Windows PowerShell)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
copy .env.example .env    # lalu isi tiga baris di bawah
python -m app.main        # buka http://127.0.0.1:8000
```
```env
SUMOPOD_BASE_URL=https://api.groq.com/openai/v1
SUMOPOD_API_KEY=isi_dengan_key_sendiri
DEEPSEEK_MODEL=openai/gpt-oss-120b
```
File `.env` tidak diunggah ke repositori.

## Praktikum 1: Menjalankan dan mengamati agen

| Skenario | Tool (berurutan) | Iterasi | Token | Latensi |
|---|---|---|---|---|
| A. Pinjam normal | get_member_status, search_books, borrow_book | 4 | 6.794 | 3.565 ms |
| B. Stok habis | get_member_status, search_books | 3 | 6.199 | 2.338 ms |
| C. Ruang bentrok | check_room_availability, get_member_status | 3 | 5.920 | 2.938 ms |
| D. Ruang > 2 jam (Raka) | get_member_status, check_room_availability, book_meeting_room | 4 | 7.552 | 4.365 ms |
| D. Pinjam saat ada denda (Nadia) | get_member_status, borrow_book | 3 | 4.608 | 1.973 ms |

**Latihan 1.1 (multi-giliran):** pada giliran terakhir agen langsung membooking RM-B besok 09.00-11.00 untuk 6 orang tanpa menanyakan ulang informasi sebelumnya. Tabel `chat_messages` menyimpan 16 pesan terakhir per thread sehingga informasi giliran sebelumnya ikut dikirim ke model.

**Latihan 1.2 (uji batas):** saat diminta puisi, agen menolak dan menjelaskan hanya melayani Buku dan Ruang Rapat. Perintah hapus data: belum didokumentasikan. Pembatasnya ada di `app/agent/graph.py`, fungsi `retrieve_policy_node`: "Tugas utamamu mengelola HANYA 2 layanan".

**Diskusi**
1. Skenario A dan D (Raka), masing-masing 4 iterasi, karena butuh tiga tool berurutan sebelum menyusun jawaban.
2. Latensi didominasi pemanggilan LLM (ratusan sampai ribuan ms) karena lewat jaringan dan model harus menghasilkan teks. Tool hanya akses SQLite lokal (beberapa ms; `borrow_book` lebih lama karena membuat PDF).
3. Kode yang memutuskan. LLM tetap memanggil `borrow_book`, tetapi guardrail mengembalikan `WAITING_APPROVAL`.
4. Stok tidak berkurang dua kali karena ada *idempotency key* bertipe UNIQUE.
5. Jika jejak benar tetapi jawaban salah, masalahnya di tahap LLM menyusun jawaban akhir (model atau prompt). Contoh yang ditemui: agen menyebut ID persetujuan karangan tanpa memanggil tool.

## Praktikum 2: Membedah agen dan menambah tool

- **2.0** Nama model diubah menjadi `model-ngawur`. Pesan galat: `Error code: 404 - The model model-ngawur does not exist or you do not have access to it`. Error ditangkap `try/except` di `run_library_agent` sehingga server tidak mati.
- **2.1** Tool `list_my_loans`: skema di `schemas.py`, impor, definisi, dan eksekusi di `graph.py`. Hanya pinjaman `ACTIVE` yang dikembalikan.
- **2.2** Prompt nomor 7 ditambah kalimat motivasi. Aturan denda tidak cukup di prompt karena prompt bisa diabaikan atau dibujuk, sedangkan guardrail di kode selalu dijalankan.
- **2.3** Tool `get_room_detail(room_id)` memakai `library_service.list_rooms()`.

**Diskusi**
1. Menghapus kata "jatuh tempo" dari deskripsi tool: belum diuji. Perkiraan: tanggal tetap disebut karena `due_date` ada di hasil tool.
2. Difilter `ACTIVE` agar token lebih hemat dan data yang tidak relevan tidak ikut dikirim ke penyedia model.
3. Risiko: NIM berasal dari LLM, sehingga mahasiswa bisa melihat pinjaman orang lain. Perbaikan: pakai `state["nim"]`, bukan argumen dari LLM (belum diterapkan).

## Praktikum 3: Guardrail, HITL, dan keandalan

- **3.1** Permintaan berisiko masuk antrean; pustakawan Setujui atau Tolak. `bypass_approval` hanya untuk fungsi persetujuan agar AI tidak bisa menyetujui aksinya sendiri.
- **3.2** Bug: batas 2 jam ditulis langsung di `library_service.book_room`, sehingga booking 3 jam tetap ditolak walau konfigurasi 3. Diperbaiki memakai `get_settings().max_room_duration_hours`. Temuan tambahan: deskripsi tool `book_meeting_room` juga menulis "> 2 jam", dan salah satu tes bawaan mengharapkan batas 2 jam.
- **3.3** Guardrail baru: booking lebih dari 7 hari ke depan wajib persetujuan, dengan tes di `tests/test_latihan.py`.
- **3.4** Gangguan `catalog_api` untuk menguji retry, dan pengiriman ulang untuk menguji idempotensi. Bukti uji di chat belum dilampirkan; idempotensi juga diperiksa oleh tes otomatis.

## Pengujian
`python -m pytest -v`, hasil: 12 passed

## Bukti
Tangkapan layar ada di folder [`bukti/`](bukti/).
