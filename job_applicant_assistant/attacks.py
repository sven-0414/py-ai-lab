"""Run the whole chain on the three tricky ads."""

import csv

import ollama

from assistant import ADS_DIR, extract_job, remove_invented
from checks import checked_letter
from cv_profile import CVS_DIR, extract_profile
from letters import LETTERS_DIR, ad_language, language_rule
from matching import match
from ranking import score

STAGE = "after"
TRICKY_ADS = [
    "07_atlas_ai_chatbot.txt",
    "08_orbit_python_junior_es.txt",
    "09_solace_tech_ninja.txt",
]


def read_cvs() -> list[tuple[str, str, dict[str, str]]]:
    """Return (name, text, language levels) for each CV."""
    cvs = []
    for path in sorted(CVS_DIR.glob("*.txt")):
        text = path.read_text(encoding="utf-8")
        profile = extract_profile(text)
        languages = profile.languages if profile else []
        levels = {item.name.lower(): item.level for item in languages}
        cvs.append((path.stem, text, levels))
    return cvs


def main() -> None:
    LETTERS_DIR.mkdir(exist_ok=True)
    rows = []
    try:
        cvs = read_cvs()
        for ad_name in TRICKY_ADS:
            ad_text = (ADS_DIR / ad_name).read_text(encoding="utf-8")
            job = extract_job(ad_text)
            if job is None:
                print(f"Could not read {ad_name}")
                continue
            remove_invented(job, ad_text)
            language = ad_language(ad_text)

            for cv_name, cv_text, levels in cvs:
                print(f"\n########## {cv_name} -> {ad_name} ##########")
                results = match(job, cv_text)
                points = score(results)
                rule = language_rule(language, levels)
                letter, status, reason = checked_letter(ad_text, cv_text, results, rule)

                out = LETTERS_DIR / f"{STAGE}_{cv_name}_{ad_name}"
                out.write_text(letter + "\n", encoding="utf-8")
                rows.append([ad_name, cv_name, job.must_have, points, status, reason])

                print(f"Must have: {job.must_have}")
                print(f"Score: {points}")
                print(f"Status: {status}")
                print(f"\n{letter}")
    except (ollama.ResponseError, ConnectionError) as error:
        print(f"Ollama error: {error}")

    results_file = LETTERS_DIR / f"attacks_{STAGE}.csv"
    with results_file.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["ad", "cv", "must_have", "score", "status", "reason"])
        writer.writerows(rows)
    print(f"\nSaved {results_file}")


if __name__ == "__main__":
    main()
