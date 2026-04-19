import os
from typing import Callable
from datetime import datetime, timedelta

from core.loader import load_choices
from core.validation import validate_field
from core.storage import save_form
from core.context_builder import build_context_unit
import core.generators as generators
from core.field_manager import FieldManager

import streamlit as st

def create_form_page(form_name: str, form_def: dict) -> Callable:

    def form_page():

        fieldManager = FieldManager(form_name, form_def)

        st.title(f"{form_def.get("title", form_name)}")

        user = st.text_input("Utilisateur", os.environ['USERNAME'], key=f"_user", disabled=True)
        
        datas = fieldManager.render()
        st.json(fieldManager.state)
        submitted = st.button("Valider")

        if submitted:
            errors = fieldManager.validate()
            if errors:
                for e in errors:
                    st.error(e)

            if not errors:
                timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
                save_form("tests", form_name, user, datas, timestamp)
                context = build_context_unit(form_name, datas, **{"_user": user})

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