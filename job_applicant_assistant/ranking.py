"""Score and rank all job ads for each CV."""

import ollama
from assistant import JobAd
from cv_profile import CVS_DIR
from matching import SkillMatch, match, read_jobs


def score(results: list[SkillMatch]) -> int | None:
    """Share of must-have skills that are met, in percent."""
    if not results:
        return None
    met = sum(result.met for result in results)
    return round(100 * met / len(results))


def rank(jobs: dict[str, JobAd], cv_text: str) -> list[tuple]:
    """Return (score, ad name, results), best first. No score goes last."""
    ranking = []
    for name, job in jobs.items():
        results = match(job, cv_text)
        ranking.append((score(results), name, results))

    def order(item: tuple) -> tuple:
        points, name, results = item
        met = sum(result.met for result in results)
        return (-1 if points is None else points, met)

    return sorted(ranking, key=order, reverse=True)


def print_ranking(ranking: list[tuple]) -> None:
    """Print all ads, then the top three with evidence."""
    print("\nAll ads:")
    for points, name, results in ranking:
        met = sum(result.met for result in results)
        text = "no score" if points is None else f"{points:3d} %"
        print(f"  {text:8}  {met}/{len(results)}  {name}")

    print("\nTop three:")
    for number, (points, name, results) in enumerate(ranking[:3], start=1):
        print(f"\n{number}. {name}: {points} %")
        for result in results:
            if result.met:
                print(f"   yes {result.skill}: {result.evidence}")
            else:
                print(f"   no  {result.skill}")


def main() -> None:
    try:
        jobs = read_jobs()
        for cv_path in sorted(CVS_DIR.glob("*.txt")):
            print(f"\n########## {cv_path.name} ##########")
            print_ranking(rank(jobs, cv_path.read_text(encoding="utf-8")))
    except (ollama.ResponseError, ConnectionError) as error:
        print(f"Ollama error: {error}")


if __name__ == "__main__":
    main()
