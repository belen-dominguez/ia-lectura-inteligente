from pathlib import Path


def load_prompt(filename: str) -> str:
    path = Path(__file__).parent.parent.parent / "prompts" / filename
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def clean_json(text: str) -> str:
    return text.strip()\
        .removeprefix("```json")\
        .removeprefix("```")\
        .removesuffix("```")\
        .strip()
