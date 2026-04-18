import json
from pathlib import Path

BASE_PATH = Path("outputs")

def save_form(family: str, form_name: str, user, data, timestamp):

    folder = BASE_PATH / family / form_name
    folder.mkdir(parents=True, exist_ok=True)

    filepath = folder / f"{timestamp}_{user}.json"

    payload = {
        "form": form_name,
        "user": user,
        "timestamp": timestamp,
        "datas": data
    }

    with open(filepath, "w") as f:
        json.dump(payload, f, indent=4, sort_keys=True, default=str)

    return filepath