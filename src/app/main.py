import os, re
from core.form_factory import create_form_page
from core.loader import load_all_forms

import streamlit as st

def slugify(name):
    return re.sub(r'[^a-z0-9]+', '_', name.lower())

FORMS = load_all_forms()

profile = st.Page("user.py", title="Utilisateur", icon=":material/thumb_up:")
settings = st.Page("settings.py", title="Settings", icon=":material/thumb_up:")

# Génération dynamique des pages
forms = [
    st.Page(
            create_form_page(name, definition),
            title=definition.get("name", name),
            url_path=slugify(f"form_{name}")
        )
    for name, definition in FORMS.items()
]

nav = st.navigation({
    f"User": [profile, settings],
    f"Formulaires": forms,
})

nav.run()