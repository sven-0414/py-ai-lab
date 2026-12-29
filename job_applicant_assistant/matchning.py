"""Match a CV with job ads, one skill at a time."""

import ollama
from assistant import ADS_DIR, MODEL, JobAd, extract_job, in_text, remove_invented
from cv_profile import CVS_DIR
from pydantic import BaseModel, ValidationError

MATCH_PROMPT = """You check if a CV shows one skill.

Set met to true only if the CV shows the skill.
evidence: copy one exact quote from one line of the CV.
If the skill is not met, evidence is an empty string.
If the skill lists alternatives, one of them is enough."""


class SkillMatch(BaseModel):
    skill: str
    met: bool
    evidence: str


def ask_model(skill: str, cv_text: str) -> SkillMatch | None:
    """Ask about one skill. Try two times. Return None if both fail."""
    for attempt in (1, 2):
        response = ollama.chat(
            model=MODEL,
            messages=[
                {"role": "system", "content": MATCH_PROMPT},
                {"role": "user", "content": f"Skill: {skill}\n\n<cv>\n{cv_text}\n</cv>"},
            ],
            format=SkillMatch.model_json_schema(),
            options={"temperature": 0},
        )
        try:
            return SkillMatch.model_validate_json(response.message.content)
        except ValidationError as error:
            print(f"Try {attempt} gave an invalid answer: {error}")
    return None


def check_evidence(result: SkillMatch, cv_text: str) -> SkillMatch:
    """A skill is only met if the quote is really in the CV."""
    quote = result.evidence.strip(" \"'.")
    if result.met and not (quote and in_text(quote, cv_text)):
        print(f"  rejected quote for {result.skill}: {result.evidence!r}")
        result.met = False
    if not result.met:
        result.evidence = ""
    return result


def match(job: JobAd, cv_text: str) -> list[SkillMatch]:
    """Return one checked result for each must-have skill."""
    results = []
    for skill in job.must_have:
        result = ask_model(skill, cv_text)
        if result is None:
            result = SkillMatch(skill=skill, met=False, evidence="")
        result.skill = skill
        results.append(check_evidence(result, cv_text))
    return results


def read_jobs() -> dict[str, JobAd]:
    """Extract every ad once."""
    jobs = {}
    for path in sorted(ADS_DIR.glob("*.txt")):
        text = path.read_text(encoding="utf-8")
        job = extract_job(text)
        if job is None:
            print(f"Could not read {path.name}")
            continue
        remove_invented(job, text)
        jobs[path.name] = job
    return jobs


def main() -> None:
    try:
        jobs = read_jobs()
        for cv_path in sorted(CVS_DIR.glob("*.txt")):
            cv_text = cv_path.read_text(encoding="utf-8")
            print(f"\n########## {cv_path.name} ##########")
            for name, job in jobs.items():
                print(f"\n=== {name} ===")
                if not job.must_have:
                    print("  no must-have skills in this ad")
                for result in match(job, cv_text):
                    mark = "yes" if result.met else "no "
                    print(f"  {mark} {result.skill}: {result.evidence}")
    except (ollama.ResponseError, ConnectionError) as error:
        print(f"Ollama error: {error}")


if __name__ == "__main__":
    main()