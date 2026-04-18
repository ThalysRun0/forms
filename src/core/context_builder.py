def build_context_all(forms_data):
    context_all = {}

    for form in forms_data:
        fname = form["form"]
        context_all[fname] = build_context_unit(fname, forms_data)

    return context_all

def build_context_unit(form_name, data, **kwargs):
    context = {}
    _data_overload = {**data, **kwargs}
    for k, v in _data_overload.items():
        context[f"{form_name}.{k}"] = str(v)

    return context