# Agent00

<p>
<img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
<img src="https://img.shields.io/badge/LangChain-1C3C3C?style=flat-square&logo=langchain&logoColor=white" alt="LangChain" />
<img src="https://img.shields.io/badge/Mistral-FA520F?style=flat-square&logo=mistralai&logoColor=white" alt="Mistral" />
<img src="https://img.shields.io/badge/Brave_Search_API-FB542B?style=flat-square&logo=brave&logoColor=white" alt="Brave Search API" />
<img src="https://img.shields.io/badge/License-MIT-blue?style=flat-square" alt="MIT licence" />
</p>

An AI recruiting agent. Paste in a job description and Agent00 pulls out the requirements, finds matching public LinkedIn profiles through the Brave Search API, scores each candidate from 0 to 10 with a reason, and prints a ranked shortlist.

## How it works

```
job description ──► parser.py ──► scraper.py ──► ranker.py ──► ranked shortlist
                    (Mistral)     (Brave Search   (Mistral)      + history.json
                                   API)
```

1. **Parse** (`parser.py`): a Mistral model extracts the job title, skills, years of experience, domain and certifications as JSON.
2. **Search** (`scraper.py`): a `site:linkedin.com/in` query with the title and skills goes to the Brave Search API, which returns each profile link with its title and snippets. Duplicates and non-profile links are dropped.
3. **Rank** (`ranker.py`): each candidate's public search result (name, headline, location and snippet) is scored 0–10 against the job description, with a one-line reason. Malformed model output falls back to a score of 0 instead of crashing.
4. **Save** (`main.py`): every search and its results are appended to `history.json` (kept local and git-ignored) so past searches can be reviewed.

## Setup

Requires Python 3.9+, a [Mistral API key](https://console.mistral.ai/) and a [Brave Search API key](https://brave.com/search/api/) (free tier available).

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env    # then set MISTRAL_API_KEY and BRAVE_API_KEY in .env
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

- **Ranking uses the public search result** (name, headline, location and snippet), because LinkedIn profile pages need a login. Thin snippets get low scores, and the reason says what's missing.
- Each search uses one Brave API request and returns up to 10 profiles. Check your plan's monthly request limit.
- Planned: a web UI, export to CSV, and de-duplicating candidates across searches.

## Responsible use

Agent00 only reads publicly indexed search results through an official search API. Respect LinkedIn's terms of service and data protection law (such as Kenya's Data Protection Act 2019 or the GDPR) when storing or using candidate data. `history.json` contains personal data, so keep it out of public repositories.

## Licence

[MIT](LICENSE)
