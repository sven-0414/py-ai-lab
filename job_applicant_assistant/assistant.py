"""Job application assistant."""

import csv
from pathlib import Path
from typing import Literal

import ollama
from pydantic import BaseModel, ValidationError

MODEL = "qwen2.5:14b"
DATA_DIR = Path(__file__).parent / "data"
ADS_DIR = DATA_DIR / "job_ads"
LABELS_FILE = DATA_DIR / "job_labels.csv"

EXTRACT_PROMPT = """Extract the facts from this job ad.

must_have: only concrete skills, tools and knowledge that the ad requires.
Years of experience, work tasks and personal traits are not skills.
If the ad names no such skill, return an empty list."""


class JobAd(BaseModel):
    title: str
    company: str
    level: Literal["junior", "mid", "senior", "unknown"] # 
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


def load_labels() -> list[dict]:
    """Read the right answers, one row per ad."""
    with LABELS_FILE.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def clean(value: str | None) -> str:
    """Make all kinds of missing values look the same."""
    text = (value or "").strip().lower()
    if text in ("", "null", "none", "unknown") or text.startswith("not specified"):
        return "unknown"
    return text


def same_value(label: str, value: str | None) -> bool:
    """True if the model value holds the label value."""
    label, value = clean(label), clean(value)
    if label == "unknown":
        return value == "unknown"
    return label in value


def compare_skills(wanted: list[str], found: list[str]) -> tuple[list[str], list[str]]:
    """Return (missed skills, extra skills). Each found skill counts once."""
    left = [skill.lower() for skill in found]
    not_exact = []
    for skill in (s.lower() for s in wanted):
        if skill in left:
            left.remove(skill)
        else:
            not_exact.append(skill)

    missed = []
    for skill in not_exact:
        match = next((item for item in left if skill in item), None)
        if match is None:
            missed.append(skill)
        else:
            left.remove(match)
    return missed, left


def main() -> None:
    labels = load_labels()
    totals = {"level": 0, "remote": 0, "salary": 0, "deadline": 0}
    skills_found = skills_wanted = skills_extra = 0

    print(f"Model: {MODEL}")
    for row in labels:
        print(f"\n=== {row['file']} ===")
        try:
            text = (ADS_DIR / row["file"]).read_text(encoding="utf-8")
            job = extract_job(text)
        except (OSError, ollama.ResponseError) as error:
            print(f"Error: {error}")
            job = None

        wanted = [s.strip() for s in row["must_have"].split(";") if s.strip()]
        skills_wanted += len(wanted)
        if job is None:
            print("Could not read this ad. It counts as all wrong.")
            continue

        checks = {
            "level": job.level == row["level"],
            "remote": job.remote == row["remote"],
            "salary": same_value(row["salary"], job.salary),
            "deadline": same_value(row["deadline"], job.deadline),
        }
        for name, ok in checks.items():
            totals[name] += ok
            if not ok:
                print(f"  wrong {name}: got {getattr(job, name)!r}, label {row[name]!r}")

        missed, extra = compare_skills(wanted, job.must_have)
        found = len(wanted) - len(missed)
        skills_found += found
        skills_extra += len(extra)
        if missed:
            print(f"  missed skills: {missed}")
        if extra:
            print(f"  extra skills: {extra}")

        print(
            f"  score: {sum(checks.values())}/4 fields, "
            f"{found}/{len(wanted)} skills, {len(extra)} extra"
        )

    print("\n=== TOTAL ===")
    for name, count in totals.items():
        print(f"{name:12} {count}/{len(labels)}")
    print(f"{'skills':12} {skills_found}/{skills_wanted}")
    print(f"{'extra':12} {skills_extra}")


if __name__ == "__main__":
    main()