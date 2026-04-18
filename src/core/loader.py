import os, json
from pathlib import Path

def load_all_forms() -> dict:
    base = Path("config/forms")
    _forms_list = []

    for folder in base.iterdir():
        for file in folder.glob("*.json"):
            with open(file) as f:
                _forms_list.append(json.load(f))
    
    _out = {}
    _index = 0
    for x in _forms_list:
        _name = list(x.keys())[0]
        _out[_name] = _forms_list[_index][_name]
        _index += 1
    return _out