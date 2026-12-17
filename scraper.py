import os
import re
import requests
from dotenv import load_dotenv

load_dotenv()

BRAVE_URL = "https://api.search.brave.com/res/v1/web/search"
TAG_RE = re.compile(r"<[^>]+>")  # Brave wraps matched words in <strong>


def _clean(text):
    return TAG_RE.sub("", text or "").strip()


def search_candidates(job_title, skills, max_results=10):
    """Return [{"url": ..., "profile": ...}] for public LinkedIn profiles that match.

    "profile" is the public search-result text (name, headline, location and
    snippets): LinkedIn profile pages need a login, so this is what the ranker scores.
    """
    api_key = os.getenv("BRAVE_API_KEY")
    if not api_key:
        raise RuntimeError("BRAVE_API_KEY is not set. Add it to .env (see .env.example).")

    query = f"site:linkedin.com/in {job_title} " + " ".join(skills or [])
    print(f"\n🔍 Searching: {query}")

    response = requests.get(
        BRAVE_URL,
        params={"q": query, "count": 20, "extra_snippets": "true"},
        headers={"Accept": "application/json", "X-Subscription-Token": api_key},
        timeout=30,
    )
    if response.status_code != 200:
        detail = response.json().get("error", {}).get("detail", response.text[:200]) \
            if response.headers.get("content-type", "").startswith("application/json") else response.text[:200]
        raise RuntimeError(f"Brave Search returned HTTP {response.status_code}: {detail}")

    candidates = []
    seen = set()
    for result in response.json().get("web", {}).get("results", []):
        url = (result.get("url") or "").split("?")[0]
        if "linkedin.com/in/" not in url or url in seen:
            continue
        seen.add(url)
        parts = [result.get("title"), result.get("description"), *result.get("extra_snippets", [])]
        candidates.append({"url": url, "profile": "\n".join(_clean(p) for p in parts if p)})
        if len(candidates) >= max_results:
            break

    return candidates
