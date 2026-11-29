"""阶段 6 收口判据：服务已起在 127.0.0.1:8123 时，抓健康/配置/DB 证据。

用法：
    .\\.venv\\Scripts\\python.exe runs\\u60-69\\healthcheck.py
"""

import json
import sqlite3
import urllib.request
from pathlib import Path

BASE = "http://127.0.0.1:8123"
ROOT = Path(__file__).resolve().parents[2]

out = {}
for path in ("/api/health", "/api/system/health"):
    r = urllib.request.urlopen(BASE + path, timeout=10)
    out[path] = {"status": r.status, "body": json.loads(r.read().decode("utf-8"))}

r = urllib.request.urlopen(BASE + "/api/settings", timeout=15)
settings = json.loads(r.read().decode("utf-8"))
out["/api/settings"] = {
    "status": 200,
    "top_keys": sorted(settings.keys()),
    "model": settings.get("model"),
    "ai_name": (settings.get("persona") or {}).get("ai_name"),
    "provider_count": len(settings.get("providers") or {}),
}

db = sqlite3.connect(str(ROOT / "data" / "easebot.db"))
out["db"] = {
    "tables": sorted(row[0] for row in db.execute("select name from sqlite_master where type='table'")),
    "settings_rows": db.execute("select count(*) from settings").fetchone()[0],
    "cron_jobs": db.execute("select count(*) from cron_jobs").fetchone()[0],
}

print(json.dumps(out, ensure_ascii=False, indent=2))