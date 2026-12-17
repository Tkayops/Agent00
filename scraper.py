from urllib.parse import quote_plus
from playwright.sync_api import sync_playwright

# Text of the search result card around each link: name, headline, location and the
# snippet that the search engine shows. LinkedIn profile pages need a login, so this
# public snippet is what the ranker scores.
RESULT_TEXT_JS = """a => {
    const card = a.closest('article') || a.parentElement?.parentElement?.parentElement;
    return (card ? card.innerText : a.innerText).trim();
}"""

def search_candidates_google(job_title, skills, max_results=10, headless=True):
    """Return [{"url": ..., "profile": ...}] for public LinkedIn profiles that match."""
    query = f"site:linkedin.com/in {job_title} " + " ".join(skills or [])
    print(f"\n🔍 Searching: {query}")
    candidates = []
    seen = set()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        page = browser.new_page()
        page.goto(f"https://duckduckgo.com/?q={quote_plus(query)}", timeout=60000)

        # Wait for result links with longer timeout
        try:
            page.wait_for_selector("a[data-testid='result-title-a']", timeout=15000)
        except Exception as e:
            print(f"❌ Error during search: {e}")
            browser.close()
            return []

        for anchor in page.query_selector_all("a[data-testid='result-title-a']"):
            href = (anchor.get_attribute("href") or "").split("?")[0]
            if "linkedin.com/in" not in href or href in seen:
                continue
            seen.add(href)
            candidates.append({"url": href, "profile": anchor.evaluate(RESULT_TEXT_JS)})
            if len(candidates) >= max_results:
                break

        browser.close()

    return candidates
