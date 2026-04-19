from typing import Any
from datetime import datetime, timedelta

from core.validation import validate_field
from core.loader import load_choices

import streamlit as st

class FieldManager:

    def __init__(self, form_name, form_def):
        self.form_name = form_name
        self.form_def = form_def
        self.state = st.session_state

    # -------------------------
    # Utils
    # -------------------------
    def _key(self, field):
        return f"{self.form_name}.{field}"

    def _get(self, field):
        return self.state.get(self._key(field))

    def _set(self, field, value):
        self.state[self._key(field)] = value

    # -------------------------
    # Initialisation
    # -------------------------
    def init_field(self, field, rules, choices=None):
        key = self._key(field)

        if key not in self.state:
            if rules["type"] == "multiselect":
                self.state[key] = []
            elif choices:
                self.state[key] = choices[0]
            else:
                self.state[key] = None
            st.session_state[key] = self.state[key]

    # -------------------------
    # Dépendances
    # -------------------------
    def handle_dependencies(self, field, rules):
        if "source" in rules and "filter_by" in rules["source"]:
            parent = rules["source"]["filter_by"]["field"]
            parent_key = self._key(parent)

            current_parent = self.state.get(parent_key)
            dep_key = self._key(field)

            # stock ancienne valeur du parent
            prev_parent_key = f"{parent_key}._index"

            if prev_parent_key not in self.state:
                self.state[prev_parent_key] = current_parent

            if self.state[prev_parent_key] != current_parent:
                # 🔥 reset champ dépendant
                self.state[dep_key] = None
                self.state[prev_parent_key] = current_parent

    # -------------------------
    # Choices dynamiques
    # -------------------------
    def get_choices(self, field, rules):
        if rules["type"] not in ["select", "multiselect"]:
            return None

        if "choices" in rules:
            return rules["choices"]

        if "source" in rules:
            return load_choices(rules["source"], self.state)

        return []

    # -------------------------
    # Validation
    # -------------------------
    def validate(self):
        errors = []

        for field, rules in self.form_def["fields"].items():
            value = self._get(field)
            valid, err = validate_field(value, rules)

            if not valid:
                errors.append(f"{field}: {err}")

        return errors

    # -------------------------
    # Rendu
    # -------------------------
    def render(self):
        results = {}

        for field, rules in self.form_def["fields"].items():
            key = self._key(field)

            # dépendances
            self.handle_dependencies(field, rules)

            # choix dynamiques
            choices = self.get_choices(field, rules)

            # init
            self.init_field(field, rules, choices)
            field_label: str = rules.get("label", field)
            field_default: Any = rules.get("default", None)
            field_disabled: bool = rules.get("disabled", False)
            field_value = self.state.get(key, field_default)
            # print(f"{key} == {field_value}")

            # sécurisation valeur
            if choices and self.state[key] not in choices:
                self.state[key] = choices[0] if rules["type"] != "multiselect" else []

            # rendu widget
            if rules["type"] == "number":
                field_format = rules.get("format", "%0.1f")
                results[field] = st.number_input(label=field_label, key=key, disabled=field_disabled, format=field_format, )

            elif rules["type"] == "date":
                minyear = rules.get("min", -10)
                maxyear = rules.get("max", 0)
                results[field] = st.date_input(label=field_label, key=key, disabled=field_disabled, 
                                              min_value=datetime.now() + timedelta(days=365*minyear), 
                                              max_value=datetime.now() + timedelta(days=365*maxyear))

            elif rules["type"] == "bool":
                field_value = False if field_value is None else field_value
                # results[field] = st.checkbox(label=field_label, key=key, disabled=field_disabled, )
                results[field] = st.checkbox(label=field_label, value=bool(field_value), disabled=field_disabled, )

            elif rules["type"] == "select":
                field_value = [] if field_value is None else field_value
                results[field] = st.selectbox(label=field_label, options=choices, key=key, disabled=field_disabled, )

            elif rules["type"] == "multiselect":
                field_value = [] if field_value is None else field_value
                results[field] = st.multiselect(label=field_label, options=choices, key=key, disabled=field_disabled, )

            elif rules["type"] == "str":
                if "category" in rules:
                    if rules["category"] == "wide":
                        results[field] = st.text_area(field_label, key=key, height=50, disabled=field_disabled, )
                else:
                    results[field] = st.text_input(field_label, key=key, disabled=field_disabled, )


        return results