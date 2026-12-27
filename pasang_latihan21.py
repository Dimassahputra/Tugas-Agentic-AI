"""Memasang Latihan 2.1 (tool list_my_loans). Jalankan dari folder proyek."""
from pathlib import Path

schemas = Path("app/agent/schemas.py")
graph = Path("app/agent/graph.py")
if not schemas.exists() or not graph.exists():
    raise SystemExit("Jalankan dari folder proyek (yang berisi folder app).")

s = schemas.read_text(encoding="utf-8")
g = graph.read_text(encoding="utf-8")
if "MyLoansInput" in s or "MyLoansInput" in g or "list_my_loans" in g:
    raise SystemExit("Sebagian/seluruh kode sudah ada. Tidak ada yang diubah.")

def harus_ada(teks):
    if teks not in g:
        raise SystemExit(f"Tidak menemukan: {teks!r}. Tidak ada yang diubah.")

# 1. skema
s = s.rstrip("\n") + '\n\n\nclass MyLoansInput(BaseModel):\n    nim: str = Field(description="NIM mahasiswa")\n'

# 2. impor
harus_ada("    MemberStatusInput,\n")
g = g.replace("    MemberStatusInput,\n", "    MemberStatusInput,\n    MyLoansInput,\n", 1)

# 3. definisi tool (setelah entri renew_book_loan)
harus_ada('"name": "renew_book_loan"')
harus_ada("RenewLoanInput.model_json_schema()")
akhir = "\n    },\n"
posisi = g.index(akhir, g.index("RenewLoanInput.model_json_schema()")) + len(akhir)
entri = '''    {
        "type": "function",
        "function": {
            "name": "list_my_loans",
            "description": "Tampilkan daftar buku yang sedang dipinjam anggota beserta tanggal jatuh tempo dan kode transaksinya.",
            "parameters": MyLoansInput.model_json_schema(),
        },
    },
'''
g = g[:posisi] + entri + g[posisi:]

# 4. eksekusi (sebelum cabang renew_book_loan)
tanda = 'elif name == "renew_book_loan":'
harus_ada(tanda)
awal = g.rfind("\n", 0, g.index(tanda)) + 1
i = g[awal:g.index(tanda)]
cabang = (
    f'{i}elif name == "list_my_loans":\n'
    f'{i}    args = MyLoansInput.model_validate(parsed_json)\n'
    f'{i}    loans = library_service.list_loans(nim=args.nim)\n'
    f'{i}    result = {{"loans": [l for l in loans if l["status"] == "ACTIVE"]}}\n'
)
g = g[:awal] + cabang + g[awal:]

schemas.write_text(s, encoding="utf-8")
graph.write_text(g, encoding="utf-8")
print("Berhasil. Latihan 2.1 terpasang di schemas.py dan graph.py.")
