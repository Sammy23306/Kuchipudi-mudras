"""Loads the mudra catalogue from the CSV and matches each mudra to its image."""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

APP_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = APP_DIR
CSV_PATH = ASSETS_DIR / "Asamyuta_Hasta_Mudras_Final.csv"
BATCH_SIZE = 5

# Words that start the "what it represents" part of each description.
_USAGE_WORDS = re.compile(
    r"\b(used|represent|denote|indicate|depict|suitable|prescribed|applied|preferred|gives a sense|application)",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Mudra:
    id: int
    name: str
    short_name: str
    image_path: Path
    description: str
    how_to: str
    usage: str


def _clean(text: str) -> str:
    text = re.sub(r"\bthump\b", "thumb", str(text).strip())
    return re.sub(r"\s+", " ", text)


def _split_description(text: str) -> tuple[str, str]:
    sentences = re.split(r"(?<=[a-z\)'])\.\s+(?=[A-Z])", text)
    for i, s in enumerate(sentences):
        if i > 0 and _USAGE_WORDS.search(s):
            how = ". ".join(sentences[:i]).rstrip(".") + "."
            use = ". ".join(sentences[i:]).rstrip(".") + "."
            return how, use
    return text, ""


def _find_image(name: str, file_name: str) -> Path | None:
    if isinstance(file_name, str) and (ASSETS_DIR / file_name).exists():
        return ASSETS_DIR / file_name
    prefix = name.replace(" ", "_")
    matches = sorted(ASSETS_DIR.glob(f"{prefix}*"))
    matches = [m for m in matches if m.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}]
    return matches[0] if matches else None


def load_mudras() -> list[Mudra]:
    df = pd.read_csv(CSV_PATH, encoding="utf-8-sig")
    mudras = []
    for _, row in df.iterrows():
        name = str(row["Mudra Name"]).strip()
        image = _find_image(name, row.get("Image File Name"))
        if image is None:
            continue
        desc = _clean(row["Description"])
        how, use = _split_description(desc)
        mudras.append(Mudra(
            id=len(mudras),
            name=name,
            short_name=name.replace(" Mudra", ""),
            image_path=image,
            description=desc,
            how_to=how,
            usage=use,
        ))
    return mudras


def batches(mudras: list[Mudra]) -> list[list[Mudra]]:
    return [mudras[i:i + BATCH_SIZE] for i in range(0, len(mudras), BATCH_SIZE)]
