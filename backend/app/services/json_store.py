
import json
from pathlib import Path


# Get the data folder path
DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# read JSON function
def read_json(filename: str):
    """
    Read data from a JSON file.
    """

    file_path = DATA_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(f"{filename} not found")

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def write_json(filename: str, data):
    """
    Write data into a JSON file.
    """

    file_path = DATA_DIR / filename

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)

    return True
