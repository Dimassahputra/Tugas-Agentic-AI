"""Uji Latihan 3.2 tanpa AI. Jalankan dari folder proyek. Data asli tidak diubah."""
import json, os, sys, tempfile
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, os.getcwd())
os.environ["DATABASE_PATH"] = str(Path(tempfile.mkdtemp()) / "uji.db")
os.environ["PDF_OUTPUT_DIR"] = tempfile.mkdtemp()

from app.config import get_settings
from app.db.database import init_db
from app.db.seed import seed_db
from app.agent.graph import _dispatch_tool
from app.observability.tracer import ExecutionTracer

init_db()
seed_db()

print("Batas jam di .env     :", get_settings().max_room_duration_hours)
aturan = Path("data/policy/aturan_ruang.md").read_text(encoding="utf-8")
print("Aturan menyebut 3 jam :", "3 jam" in aturan)

besok = (date.today() + timedelta(days=1)).isoformat()
data = {"nim": "2301001", "room_id": "RM-A", "booking_date": besok,
        "start_hour": 9, "end_hour": 12, "attendees": 4, "purpose": "rapat proyek"}
hasil = _dispatch_tool("book_meeting_room", json.dumps(data), {"thread_id": "uji"}, ExecutionTracer("uji"))[0]
print("\nHasil book_meeting_room (09.00-12.00):")
print(json.dumps(hasil, indent=2, ensure_ascii=False))
