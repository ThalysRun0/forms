import os
from typing import Callable
from datetime import datetime, timedelta

from core.validation import validate_field
from core.storage import save_form
from core.context_builder import build_context_unit
import core.generators as generators

import streamlit as st

def create_form_page(form_name: str, form_def: dict) -> Callable:

    def form_page():
        with st.form(key=f"form_{form_name}"):
            st.title(f"{form_def.get("title", form_name)}")

            user = st.text_input("Utilisateur", os.environ['USERNAME'], key=f"_user", disabled=True)
            inputs = {}

            for field, rules in form_def["fields"].items():
                field_type: str = rules.get("type")
                field_disabled: bool = rules.get("disabled", False)
                key = f"{field}"

                if field_type == "int":
                    inputs[field] = st.number_input(field, key=key, disabled=field_disabled)

                elif field_type == "date":
                    minyear = rules.get("min", -10)
                    maxyear = rules.get("max", 0)
                    inputs[field] = st.date_input(field, key=key, disabled=field_disabled, 
                                                  min_value=datetime.now() + timedelta(days=365*minyear), 
                                                  max_value=datetime.now() + timedelta(days=365*maxyear))

                elif field_type == "bool":
                    inputs[field] = st.checkbox(field, key=key, disabled=field_disabled)

                elif field_type == "str":
                    if "category" in rules:
                        if rules["category"] == "wide":
                            inputs[field] = st.text_area(field, key=key, height=50, disabled=field_disabled)
                        else:
                            inputs[field] = st.text_input(field, key=key, disabled=field_disabled)
                    else:
                        inputs[field] = st.text_input(field, key=key, disabled=field_disabled)

                elif field_type == "select":
                    inputs[field] = st.selectbox(field, rules["choices"], key=key, disabled=field_disabled)

                else:
                    inputs[field] = st.text_input(field, key=key, disabled=field_disabled)

            submitted = st.form_submit_button("Valider")

            if submitted:
                errors = []

                for field, rules in form_def["fields"].items():
                    valid, err = validate_field(inputs[field], rules)
                    if not valid:
                        errors.append(f"{field}: {err}")

                if errors:
                    for e in errors:
                        st.error(e)

                if not errors:
                    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
                    save_form("tests", form_name, user, inputs, timestamp)
                    context = build_context_unit(form_name, inputs, **{"_user": user})

                    result = False
                    match form_def.get("generator", "odt"):
                        case "odt":
                            result, message = generators.generate_odt(
                                "tests", 
                                form_name, 
                                form_def.get("template", None),
                                context, 
                                timestamp, 
                                os.environ['USERNAME']
                            )
                    if result:
                        st.success("Document généré")
                    else:
                        st.error(message)
    
    return form_page