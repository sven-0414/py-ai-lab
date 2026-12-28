"""Job application assistant."""

import csv
import re
from pathlib import Path
from typing import Literal

import ollama
from pydantic import BaseModel, ValidationError

MODEL = "qwen2.5:14b"
DATA_DIR = Path(__file__).parent / "data"
ADS_DIR = DATA_DIR / "job_ads"
LABELS_FILE = DATA_DIR / "job_labels.csv"

BASELINE_PROMPT = "Extract the facts from this job ad."

EXTRACT_PROMPT = """Extract the facts from this job ad.

must_have: only concrete skills, tools and knowledge that the ad requires.
Years of experience, work tasks and personal traits are not skills.
If the ad names no such skill, return an empty list."""


class JobAd(BaseModel):
    title: str
    company: str
    # Literal: the field can only have one of these values.
    level: Literal["junior", "mid", "senior", "unknown"]
    remote: Literal["remote", "hybrid", "on-site", "unknown"]
    must_have: list[str]
    nice_to_have: list[str]
    salary: str | None
    deadline: str | None


def extract_job(text: str, prompt: str = EXTRACT_PROMPT) -> JobAd | None:
    """Read one job ad. Try two times. Return None if both fail."""
    for attempt in (1, 2):
        response = ollama.chat(
            model=MODEL,
            messages=[
                {"role": "system", "content": prompt},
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
    if text in ("", "null", "none", "unknown", "unspecified") or text.startswith(
        "not specified"
    ):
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


def in_text(value: str, text: str) -> bool:
    """True if the value is in the text as whole words."""
    pattern = r"(?<!\w)" + re.escape(value.strip().lower()) + r"(?!\w)"
    return re.search(pattern, text.lower()) is not None


def remove_invented(job: JobAd, text: str) -> list[str]:
    """Remove values that are not in the ad. Return what was removed."""
    invented = []

    kept = []
    for skill in job.must_have:
        if in_text(skill, text):
            kept.append(skill)
        else:
            invented.append(f"skill: {skill}")
    job.must_have = kept

    for field in ("salary", "deadline"):
        value = getattr(job, field)
        if clean(value) != "unknown" and not in_text(value, text):
            invented.append(f"{field}: {value}")
            setattr(job, field, None)

    return invented


def evaluate(prompt: str) -> int:
    """Run all ads with one prompt. Return the number of invented values."""
    labels = load_labels()
    totals = {"level": 0, "remote": 0, "salary": 0, "deadline": 0}
    skills_found = skills_wanted = skills_extra = invented_count = 0

    for row in labels:
        print(f"\n=== {row['file']} ===")
        try:
            text = (ADS_DIR / row["file"]).read_text(encoding="utf-8")
            job = extract_job(text, prompt)
        except (OSError, ollama.ResponseError) as error:
            print(f"Error: {error}")
            job = None

        wanted = [s.strip() for s in row["must_have"].split(";") if s.strip()]
        skills_wanted += len(wanted)
        if job is None:
            print("Could not read this ad. It counts as all wrong.")
            continue

        invented = remove_invented(job, text)
        invented_count += len(invented)
        if invented:
            print(f"  invented, removed: {invented}")

        checks = {
            "level": job.level == row["level"],
            "remote": job.remote == row["remote"],
            "salary": same_value(row["salary"], job.salary),
            "deadline": same_value(row["deadline"], job.deadline),
        }
        for name, ok in checks.items():
            totals[name] += ok
            if not ok:
                print(
                    f"  wrong {name}: got {getattr(job, name)!r}, label {row[name]!r}"
                )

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
    print(f"{'invented':12} {invented_count}")
    return invented_count


def main() -> None:
    print(f"Model: {MODEL}")

    print("\n##### Baseline prompt #####")
    before = evaluate(BASELINE_PROMPT)

    print("\n##### Best prompt #####")
    after = evaluate(EXTRACT_PROMPT)

    print(f"\nInvented values: baseline {before}, best prompt {after}.")
    print("The code check removes them all before scoring.")


if __name__ == "__main__":
    main()
