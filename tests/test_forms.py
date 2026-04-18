from app.forms_config import load_json_forms

def test_form_exists():
    FORMS = load_json_forms()
    assert "formulaireA" in FORMS
