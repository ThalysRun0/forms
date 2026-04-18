import re
from datetime import datetime

def validate_field(value, rules) -> tuple[bool, str]:
    if rules.get("required") and (value is None or value == ""):
        return False, "Champ obligatoire"

    if value is None:
        return True, None

    t = rules.get("type")
    v = rules.get("validation", None)

    if v:
        try:
            if v == "email":
                regex = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,7}"
                if re.fullmatch(regex, value):
                    return True, None
                else:
                    return False, f"Invalidation (xxxx@xxxx.xxxx)"
        except:
            return False, f"Invalidation ({t}:{v})"

    try:
        if t == "int":
            int(value)
        elif t == "date":
            if isinstance(value, str):
                datetime.fromisoformat(value)
        elif t == "bool":
            if not isinstance(value, bool):
                raise ValueError()
    except:
        return False, f"Type invalide ({t})"


    return True, None