import json
from pathlib import Path
from datetime import datetime

DATA_FILE = Path(__file__).resolve().parent / "player_data.json"

def load_data():
    if not DATA_FILE.exists():
        data = {"nickname": "Player", "sessions": []}
        save_data(data)
        return data
    try:
        with DATA_FILE.open("r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            raise ValueError("Invalid data format")
        data.setdefault("nickname", "Player")
        data.setdefault("sessions", [])
        return data
    except (json.JSONDecodeError, OSError, ValueError):
        backup = DATA_FILE.with_suffix(".corrupt.json")
        try:
            DATA_FILE.replace(backup)
        except OSError:
            pass
        data = {"nickname": "Player", "sessions": []}
        save_data(data)
        return data

def save_data(data):
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    temp = DATA_FILE.with_suffix(".tmp")
    with temp.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    temp.replace(DATA_FILE)

def add_session(data, shots, headshots, note=""):
    data.setdefault("sessions", []).append({
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "shots": int(shots),
        "headshots": int(headshots),
        "note": str(note)[:120]
    })

def accuracy_percent(headshots, shots):
    return round((headshots / shots) * 100, 1) if shots else 0.0
