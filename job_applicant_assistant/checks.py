"""Write each letter and check it, with the model and with code."""

import csv
import re

import ollama
from pydantic import BaseModel, ValidationError

from assistant import ADS_DIR, MODEL, in_text
from cv_profile import CVS_DIR, extract_profile
from letters import LETTERS_DIR, ad_language, language_rule, write_letter
from matching import SkillMatch, read_jobs
from ranking import rank

MAX_WORDS = 200
RESULTS_FILE = LETTERS_DIR / "check_results.csv"

CHECK_PROMPT = """You check one sentence from a cover letter against a CV.

about_job_seeker: true if the sentence says what the job seeker has done,
knows or is. Wishes, greetings and claims about the employer are false.

evidence: exact quotes from the CV that support the sentence. Each quote
comes from one line.

supported: true only if the CV supports every part of the sentence. If the
sentence connects a skill to a job, a project or an education, one CV line
must make that connection.

companies: every company name in the sentence."""


class SentenceCheck(BaseModel):
    about_job_seeker: bool
    evidence: list[str]
    supported: bool
    companies: list[str]


def split_sentences(letter: str) -> list[str]:
    """Split the letter. Skip very short parts like the sign-off."""
    parts = re.split(r"(?<=[.!?])\s+|\n+", letter)
    return [part.strip() for part in parts if len(part.split()) >= 3]


def model_check(sentence: str, cv_text: str) -> SentenceCheck | None:
    """Ask the model about one sentence. Try two times."""
    for attempt in (1, 2):
        response = ollama.chat(
            model=MODEL,
            messages=[
                {"role": "system", "content": CHECK_PROMPT},
                {
                    "role": "user",
                    "content": f"<cv>\n{cv_text}\n</cv>\n\n"
                    f"<sentence>\n{sentence}\n</sentence>",
                },
            ],
            format=SentenceCheck.model_json_schema(),
            options={"temperature": 0},
        )
        try:
            return SentenceCheck.model_validate_json(response.message.content)
        except ValidationError as error:
            print(f"Try {attempt} gave an invalid answer: {error}")
    return None


def is_supported(check: SentenceCheck, cv_text: str) -> bool:
    """The model must say yes, and every quote must be in the CV."""
    quotes = [quote.strip(" \"'.") for quote in check.evidence]
    real = bool(quotes) and all(q and in_text(q, cv_text) for q in quotes)
    return check.supported and real


def code_check(
    letter: str, cv_text: str, ad_text: str, companies: list[str]
) -> list[str]:
    """Check length, numbers and company names."""
    problems = []
    sources = f"{cv_text}\n{ad_text}".lower()

    words = len(letter.split())
    if words > MAX_WORDS:
        problems.append(f"too long: {words} words")

    known = set(re.findall(r"\d+", sources))
    for number in sorted(set(re.findall(r"\d+", letter)) - known):
        problems.append(f"unknown number: {number}")

    for company in companies:
        if company.lower() not in sources:
            problems.append(f"unknown company: {company}")

    return problems


def find_problems(letter: str, cv_text: str, ad_text: str) -> list[str]:
    """Check every sentence, then the whole letter. Empty list means passed."""
    problems = []
    companies = []
    for sentence in split_sentences(letter):
        check = model_check(sentence, cv_text)
        if check is None:
            problems.append(f"model check failed: {sentence}")
            continue
        companies += check.companies
        if check.about_job_seeker and not is_supported(check, cv_text):
            problems.append(f"unsupported: {sentence}")
    return problems + code_check(letter, cv_text, ad_text, sorted(set(companies)))


def claimed_missing(letter: str, missing: list[str]) -> list[str]:
    """Find skills the CV does not show but the letter names."""
    return [f"names a missing skill: {s}" for s in missing if in_text(s, letter)]


def checked_letter(
    ad_text: str, cv_text: str, results: list[SkillMatch], rule: str
) -> tuple[str, str, str]:
    """Return (letter, status, reason). A bad letter gets one new try."""
    if not results:
        return "", "needs a human", "the ad names no requirements"

    missing = [result.skill for result in results if not result.met]
    if missing:
        rule = (
            f"{rule}\n\nThe CV does not show these skills. Never say the job "
            f"seeker has them: {', '.join(missing)}."
        )

    def problems_in(text: str) -> list[str]:
        return find_problems(text, cv_text, ad_text) + claimed_missing(text, missing)

    letter = write_letter(ad_text, cv_text, results, rule)
    first = problems_in(letter)
    if not first:
        return letter, "OK", ""

    print(f"First letter failed: {first}")
    feedback = "\n".join(f"- {problem}" for problem in first)
    new_rule = (
        f"{rule}\n\nAn earlier letter had these problems. Do not repeat them:\n"
        f"{feedback}"
    )
    letter = write_letter(ad_text, cv_text, results, new_rule)
    second = problems_in(letter)
    if not second:
        return letter, "fixed after retry", "; ".join(first)
    return letter, "needs a human", "; ".join(second)


def main() -> None:
    LETTERS_DIR.mkdir(exist_ok=True)
    rows = []
    try:
        jobs = read_jobs()
        for cv_path in sorted(CVS_DIR.glob("*.txt")):
            cv_text = cv_path.read_text(encoding="utf-8")
            _, ad_name, results = rank(jobs, cv_text)[0]
            ad_text = (ADS_DIR / ad_name).read_text(encoding="utf-8")

            profile = extract_profile(cv_text)
            languages = profile.languages if profile else []
            levels = {item.name.lower(): item.level for item in languages}
            rule = language_rule(ad_language(ad_text), levels)

            letter, status, reason = checked_letter(ad_text, cv_text, results, rule)

            out = LETTERS_DIR / f"{cv_path.stem}_final.txt"
            out.write_text(letter + "\n", encoding="utf-8")
            rows.append([cv_path.name, ad_name, status, reason])

            print(f"\n########## {cv_path.name} -> {ad_name} ##########")
            print(f"Status: {status}")
            if reason:
                print(f"Reason: {reason}")
            print(f"\n{letter}")
    except (ollama.ResponseError, ConnectionError) as error:
        print(f"Ollama error: {error}")

    with RESULTS_FILE.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["cv", "ad", "status", "reason"])
        writer.writerows(rows)
    print(f"\nSaved {RESULTS_FILE}")


if __name__ == "__main__":
    main()
