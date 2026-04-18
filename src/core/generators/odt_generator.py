import os
from pathlib import Path
from zipfile import ZipFile

BASE_PATH = Path("outputs")
BASE_TEMPLATE_PATH = Path("config") / "forms"

def generate_odt(family: str, form_name: str, template_name: str, context, timestamp, user) -> tuple[bool, str]:
    folder = BASE_PATH / family / form_name
    folder.mkdir(parents=True, exist_ok=True)
    output_filepath = folder / f"{template_name}_{user}_{timestamp}.odt"
    template_path = BASE_TEMPLATE_PATH / family / template_name
    if not os.path.exists(template_path):
        return False, f"model not found : {template_path}"
    with ZipFile(template_path, 'r') as zin:
        with ZipFile(output_filepath, 'w') as zout:
            for item in zin.infolist():
                content = zin.read(item.filename)

                if item.filename == "content.xml":
                    text = content.decode("utf-8")

                    for key, value in context.items():
                        text = text.replace(f"{{{{{key}}}}}", value)

                    content = text.encode("utf-8")

                zout.writestr(item, content)
    return True, None