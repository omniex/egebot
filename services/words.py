import json
import random
from pathlib import Path


DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "words.json"


def load_words() -> list[dict]:
    with open(DATA_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def get_random_word() -> dict:
    words = load_words()
    return random.choice(words)