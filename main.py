import json
import datetime

from parser import parse_job_description
from scraper import search_candidates
from ranker import rank_candidate

HISTORY_FILE = "history.json"

def save_to_history(job, candidates):
    entry = {
        "timestamp": datetime.datetime.now().isoformat(),
        "job_description": job,
        "candidates": candidates
    }
    try:
        with open(HISTORY_FILE, "r") as f:
            history = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        history = []

    history.append(entry)
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=2)

def main():
    job_description = input("Paste job description:\n")

    # 1. Parse the job description
    parsed = parse_job_description(job_description)
    print("\nParsed Job Details:\n", parsed)
    if not parsed or not parsed.get("job_title"):
        print("Could not read a job title from the description. Try again with more detail.")
        return

    # 2. Search public LinkedIn profiles with the Brave Search API
    try:
        found = search_candidates(parsed['job_title'], parsed.get('skills', []))
        print(f"\nFound {len(found)} profiles")
    except Exception as e:
        print(f"An error occurred during candidate search: {e}")
        found = []

    # 3. Evaluate and rank candidates
    candidates = []
    for person in found:
        print(f"\nRanking candidate: {person['url']}")
        result = rank_candidate(job_description, person["profile"])
        print(result)
        candidates.append({"url": person["url"], "profile": person["profile"], "evaluation": result})

    # 4. Save to history
    save_to_history(job_description, candidates)

    # 5. Print ranked candidates
    print("\n=== Ranked Candidates ===")
    for c in sorted(candidates, key=lambda x: json.loads(x["evaluation"])["score"], reverse=True):
        summary = json.loads(c["evaluation"])
        print(f"{c['url']}: Score {summary['score']} – {summary['reason']}")

if __name__ == "__main__":
    main()
