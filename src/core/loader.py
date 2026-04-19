import os, csv, json
from typing import Any
from pathlib import Path

import streamlit as st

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


def load_choices(form_name: str, source_def, current_inputs=None):
    datas = load_csv(source_def["file"])
    column = source_def["column"]
    # filtre dépendant
    if "depends" in source_def and current_inputs:
        ref_field_form = f"{form_name}.{source_def["depends"]["field"]}"
        ref_field_source = source_def["depends"]["field"]
        ref_value = current_inputs.get(ref_field_form)
        datas = [row for row in datas if row.get(ref_field_source) == str(ref_value)]

    values = [row[column] for row in datas if column in row]

    return sorted(set(values))


def get_file_mtime(file_path) -> float:
    return Path(file_path).stat().st_mtime


@st.cache_data
def _load_csv_cached(file_path, mtime) -> list[dict[str|Any,str|Any]]:
    """Lecture réelle du CSV (mise en cache)"""
    with open(file_path, newline='', encoding="utf-8") as f:
        reader = list(csv.DictReader(f))
    return reader


def load_csv(file_path):
    """Wrapper avec invalidation automatique"""
    if not os.path.exists(file_path):
        return None
    mtime = get_file_mtime(file_path)
    return _load_csv_cached(file_path, mtime)