"""Job application assistant."""

from pathlib import Path
from typing import Literal

import ollama
from pydantic import BaseModel, ValidationError

MODEL = "qwen2.5:14b"
ADS_DIR = Path(__file__).parent / "data" / "job_ads"

# Prompt version 1. Simple on purpose, we improve it in step 3.
EXTRACT_PROMPT = "Extract the facts from this job ad."


class JobAd(BaseModel):
    title: str
    company: str
    level: Literal["junior", "mid", "senior", "unknown"]
    remote: Literal["remote", "hybrid", "on-site", "unknown"]
    must_have: list[str]
    nice_to_have: list[str]
    salary: str | None
    deadline: str | None


def extract_job(text: str) -> JobAd | None:
    """Read one job ad. Try two times. Return None if both fail."""
    for attempt in (1, 2):
        response = ollama.chat(
            model=MODEL,
            messages=[
                {"role": "system", "content": EXTRACT_PROMPT},
                {"role": "user", "content": text},
            ],
            format=JobAd.model_json_schema(),
            options={"temperature": 0},
        )
        try:
            return JobAd.model_validate_json(response.message.content)
        except ValidationError as error:
            print(f"Try {attempt} gave an invalid answer: {error}")
    return None


def main() -> None:
    paths = sorted(ADS_DIR.glob("*.txt"))
    if not paths:
        print(f"No job ads found in {ADS_DIR}")
        return

    for path in paths:
        print(f"\n=== {path.name} ===")
        try:
            job = extract_job(path.read_text(encoding="utf-8"))
        except (ollama.ResponseError, ConnectionError) as error:
            print(f"Ollama error: {error}")
            continue

        if job is None:
            print("Could not read this ad.")
        else:
            print(job.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
