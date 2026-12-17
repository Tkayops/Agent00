# Agent00

<p>
<img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
<img src="https://img.shields.io/badge/LangChain-1C3C3C?style=flat-square&logo=langchain&logoColor=white" alt="LangChain" />
<img src="https://img.shields.io/badge/Mistral-FA520F?style=flat-square&logo=mistralai&logoColor=white" alt="Mistral" />
<img src="https://img.shields.io/badge/Playwright-2EAD33?style=flat-square&logo=playwright&logoColor=white" alt="Playwright" />
<img src="https://img.shields.io/badge/License-MIT-blue?style=flat-square" alt="MIT licence" />
</p>

An AI recruiting agent. Paste in a job description and Agent00 pulls out the requirements, finds matching public LinkedIn profiles, scores each candidate from 0 to 10 with a reason, and prints a ranked shortlist.

## How it works

```
job description ──► parser.py ──► scraper.py ──► ranker.py ──► ranked shortlist
                    (Mistral)     (DuckDuckGo     (Mistral)      + history.json
                                   via Playwright)
```

1. **Parse** (`parser.py`): a Mistral model extracts the job title, skills, years of experience, domain and certifications as JSON.
2. **Search** (`scraper.py`): Playwright runs a `site:linkedin.com/in` search on DuckDuckGo with the title and skills, and collects the profile links.
3. **Rank** (`ranker.py`): each candidate is scored 0–10 against the job description, with a one-line reason. Malformed model output falls back to a score of 0 instead of crashing.
4. **Save** (`main.py`): every search and its results are appended to `history.json` so past searches can be reviewed.

## Setup

Requires Python 3.9+ and a [Mistral API key](https://console.mistral.ai/).

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
cp .env.example .env    # then set MISTRAL_API_KEY in .env
```

## Usage

```bash
python main.py
```

Paste the job description when prompted. Example output:

```
=== Ranked Candidates ===
https://www.linkedin.com/in/...: Score 8 – 4 years of Spring Boot and PostgreSQL in fintech
https://www.linkedin.com/in/...: Score 6 – Strong Java backend, no AWS or CI/CD mentioned
```

## Limitations and roadmap

- **Ranking uses the search result, not the full profile.** The candidate's profile URL is passed to the model, and the profile page itself isn't fetched yet. Next step: fetch the public profile text (or search snippet) and rank on that.
- The browser runs visibly (`headless=False`) for debugging. Set `headless=True` in `scraper.py` for unattended runs.
- DuckDuckGo may rate-limit or change its result markup, which breaks the `result-title-a` selector.
- Planned: a web UI, export to CSV, and de-duplicating candidates across searches.

## Responsible use

Agent00 only reads publicly indexed search results. Respect LinkedIn's terms of service and data protection law (such as Kenya's Data Protection Act 2019 or the GDPR) when storing or using candidate data. `history.json` contains personal data, so keep it out of public repositories.

## Licence

[MIT](LICENSE)
