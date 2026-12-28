"""Turn a CV into a profile."""

from typing import Literal

import ollama
from pydantic import BaseModel, ValidationError

from assistant import DATA_DIR, MODEL

CVS_DIR = DATA_DIR / "cvs"

PROFILE_PROMPT = """Extract the facts from this CV.

Copy the words exactly as written. Do not add anything."""


class Experience(BaseModel):
    role: str
    place: str
    years: str


class Language(BaseModel):
    name: str
    level: Literal["native", "fluent", "intermediate", "basic", "unknown"]


class Profile(BaseModel):
    name: str
    skills: list[str]
    experience: list[Experience]
    education: list[str]
    languages: list[Language]


def extract_profile(text: str) -> Profile | None:
    """Read one CV. Try two times. Return None if both fail."""
    for attempt in (1, 2):
        response = ollama.chat(
            model=MODEL,
            messages=[
                {"role": "system", "content": PROFILE_PROMPT},
                {"role": "user", "content": text},
            ],
            format=Profile.model_json_schema(),
            options={"temperature": 0},
        )
        try:
            return Profile.model_validate_json(response.message.content)
        except ValidationError as error:
            print(f"Try {attempt} gave an invalid answer: {error}")
    return None


def main() -> None:
    paths = sorted(CVS_DIR.glob("*.txt"))
    if not paths:
        print(f"No CVs found in {CVS_DIR}")
        return

    for path in paths:
        print(f"\n=== {path.name} ===")
        try:
            profile = extract_profile(path.read_text(encoding="utf-8"))
        except (ollama.ResponseError, ConnectionError) as error:
            print(f"Ollama error: {error}")
            continue

        if profile is None:
            print("Could not read this CV.")
        else:
            print(profile.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
