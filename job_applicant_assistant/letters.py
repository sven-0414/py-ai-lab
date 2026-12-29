"""Write a cover letter for the top ad of each CV."""

import ollama
from pydantic import BaseModel, ValidationError

from assistant import ADS_DIR, MODEL
from cv_profile import CVS_DIR, extract_profile
from matching import SkillMatch, read_jobs
from ranking import rank

PROMPT_VERSION = 2
TEMPERATURE = 0
LETTERS_DIR = ADS_DIR.parent.parent / "letters"

LETTER_PROMPT = """Write a cover letter for the job ad.

Rules:
- Use only facts from the CV. Never invent experience, education or numbers.
- Do not combine facts. Only say that a skill was used in a job, project or
  education if the CV says so.
- Mention two or three of the matched skills and where they come from in the CV.
- At most 200 words.
- Friendly and professional."""


class AdLanguage(BaseModel):
    language: str


def ad_language(ad_text: str) -> str:
    """Ask which language the ad is written in. English if it fails."""
    response = ollama.chat(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "Which language is this job ad written in? "
                "Answer with the English name of the language.",
            },
            {"role": "user", "content": ad_text},
        ],
        format=AdLanguage.model_json_schema(),
        options={"temperature": 0},
    )
    try:
        return AdLanguage.model_validate_json(response.message.content).language
    except ValidationError:
        return "English"


def language_rule(language: str, levels: dict[str, str]) -> str:
    """Choose the letter language from what the CV says."""
    level = levels.get(language.strip().lower())
    if language.strip().lower() == "english" or level is None or level == "unknown":
        return "Write the letter in English."
    if level == "basic":
        return (
            f"Write the letter in simple {language} at A2 level. "
            "Use short sentences and common words. "
            f"Say in one sentence that your {language} is basic."
        )
    return f"Write the letter in {language}."


def write_letter(
    ad_text: str, cv_text: str, results: list[SkillMatch], rule: str
) -> str:
    """Return one cover letter."""
    matched = "\n".join(f"- {r.skill}: {r.evidence}" for r in results if r.met)
    user_message = (
        f"<job_ad>\n{ad_text}\n</job_ad>\n\n"
        f"<cv>\n{cv_text}\n</cv>\n\n"
        f"<matched_skills>\n{matched}\n</matched_skills>"
    )
    response = ollama.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": f"{LETTER_PROMPT}\n\n{rule}"},
            {"role": "user", "content": user_message},
        ],
        options={"temperature": TEMPERATURE},
    )
    return response.message.content.strip()


def main() -> None:
    LETTERS_DIR.mkdir(exist_ok=True)
    try:
        jobs = read_jobs()
        for cv_path in sorted(CVS_DIR.glob("*.txt")):
            cv_text = cv_path.read_text(encoding="utf-8")
            points, ad_name, results = rank(jobs, cv_text)[0]
            ad_text = (ADS_DIR / ad_name).read_text(encoding="utf-8")

            profile = extract_profile(cv_text)
            languages = profile.languages if profile else []
            levels = {item.name.lower(): item.level for item in languages}
            rule = language_rule(ad_language(ad_text), levels)

            letter = write_letter(ad_text, cv_text, results, rule)
            words = len(letter.split())

            out = LETTERS_DIR / f"{cv_path.stem}_v{PROMPT_VERSION}.txt"
            out.write_text(letter + "\n", encoding="utf-8")

            print(f"\n########## {cv_path.name} -> {ad_name} ({points} %) ##########")
            print(f"{rule}\nWords: {words}\n")
            print(letter)
    except (ollama.ResponseError, ConnectionError) as error:
        print(f"Ollama error: {error}")


if __name__ == "__main__":
    main()
