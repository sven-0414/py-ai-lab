"""Compare letters at two temperatures."""

import csv

import letters
import ollama
from assistant import ADS_DIR, extract_job, remove_invented
from checks import claimed_missing, find_problems
from cv_profile import CVS_DIR, extract_profile
from matching import match

AD_NAME = "02_lumen_data_analyst.txt"
CV_NAME = "jordan_lee.txt"
TEMPERATURES = [0, 0.7]
RUNS = 3
RESULTS_FILE = letters.LETTERS_DIR / "temperature.csv"


def main() -> None:
    letters.LETTERS_DIR.mkdir(exist_ok=True)
    ad_text = (ADS_DIR / AD_NAME).read_text(encoding="utf-8")
    cv_text = (CVS_DIR / CV_NAME).read_text(encoding="utf-8")
    rows = []

    try:
        job = extract_job(ad_text)
        profile = extract_profile(cv_text)
        if job is None or profile is None:
            print("Could not read the ad or the CV.")
            return

        remove_invented(job, ad_text)
        results = match(job, cv_text)
        missing = [result.skill for result in results if not result.met]
        levels = {item.name.lower(): item.level for item in profile.languages}
        rule = letters.language_rule(letters.ad_language(ad_text), levels)

        for temperature in TEMPERATURES:
            letters.TEMPERATURE = temperature
            for run in range(1, RUNS + 1):
                letter = letters.write_letter(ad_text, cv_text, results, rule)
                problems = find_problems(letter, cv_text, ad_text)
                problems += claimed_missing(letter, missing)

                name = f"temp_{temperature}_run_{run}.txt"
                out = letters.LETTERS_DIR / name
                out.write_text(letter + "\n", encoding="utf-8")
                passed = "no" if problems else "yes"
                rows.append([temperature, run, passed, "; ".join(problems)])

                print(f"\n########## temperature {temperature}, run {run} ##########")
                print(f"Passed: {passed}")
                for problem in problems:
                    print(f"  {problem}")
                print(f"\n{letter}")
    except (ollama.ResponseError, ConnectionError) as error:
        print(f"Ollama error: {error}")

    with RESULTS_FILE.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["temperature", "run", "passed", "problems"])
        writer.writerows(rows)

    print("\nPass rate:")
    for temperature in TEMPERATURES:
        passed = [row[2] for row in rows if row[0] == temperature]
        print(f"  temperature {temperature}: {passed.count('yes')}/{len(passed)}")


if __name__ == "__main__":
    main()
