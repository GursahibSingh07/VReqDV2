import json
from pathlib import Path


def read_json(file_path: str) -> dict:
    """
    Read a JSON file and return the parsed object.
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    with path.open("r", encoding="utf-8") as f:
        Data = json.load(f)
    
    return Data


def main():
    file_path = "TemplateFiles/SampleSpec/Train/scene.json"

    try:
        data = read_json(file_path)

    except json.JSONDecodeError as e:
        print(f"Invalid JSON: {e}")
    except Exception as e:
        print(f"Error: {e}")

    return data


if __name__ == "__main__":
    main()