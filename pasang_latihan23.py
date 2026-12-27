"""Memasang Latihan 2.3 (tool get_room_detail). Jalankan dari folder proyek."""
from pathlib import Path

schemas = Path("app/agent/schemas.py")
graph = Path("app/agent/graph.py")
if not schemas.exists() or not graph.exists():
    raise SystemExit("Jalankan dari folder proyek (yang berisi folder app).")

s = schemas.read_text(encoding="utf-8")
g = graph.read_text(encoding="utf-8")
if "RoomDetailInput" in s or "RoomDetailInput" in g or "get_room_detail" in g:
    raise SystemExit("Sebagian/seluruh kode sudah ada. Tidak ada yang diubah.")

def harus_ada(teks):
    if teks not in g:
        raise SystemExit(f"Tidak menemukan: {teks!r}. Tidak ada yang diubah.")

# 1. skema
s = s.rstrip("\n") + '\n\n\nclass RoomDetailInput(BaseModel):\n    room_id: str = Field(description="Kode ruang, contoh RM-A, RM-B, RM-C")\n'

# 2. impor
harus_ada("    RenewLoanInput,\n")
g = g.replace("    RenewLoanInput,\n", "    RenewLoanInput,\n    RoomDetailInput,\n", 1)

# 3. definisi tool (di awal daftar)
tanda_daftar = "TOOL_DEFINITIONS: list[dict[str, Any]] = [\n"
harus_ada(tanda_daftar)
entri = '''    {
        "type": "function",
        "function": {
            "name": "get_room_detail",
            "description": "Tampilkan nama, lantai, kapasitas, dan fasilitas satu ruang rapat berdasarkan kode ruang.",
            "parameters": RoomDetailInput.model_json_schema(),
        },
    },
'''
g = g.replace(tanda_daftar, tanda_daftar + entri, 1)

# 4. eksekusi
tanda = 'elif name == "check_room_availability":'
harus_ada(tanda)
awal = g.rfind("\n", 0, g.index(tanda)) + 1
i = g[awal:g.index(tanda)]
cabang = (
    f'{i}elif name == "get_room_detail":\n'
    f'{i}    args = RoomDetailInput.model_validate(parsed_json)\n'
    f'{i}    rooms = library_service.list_rooms()\n'
    f'{i}    room = next((r for r in rooms if r["room_id"] == args.room_id.upper()), None)\n'
    f'{i}    result = room or {{"error": f"Ruang {{args.room_id}} tidak ditemukan."}}\n'
    f'\n'
)
g = g[:awal] + cabang + g[awal:]

schemas.write_text(s, encoding="utf-8")
graph.write_text(g, encoding="utf-8")
print("Berhasil. Latihan 2.3 terpasang di schemas.py dan graph.py.")
