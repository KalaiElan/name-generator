# Self-Refining Name Generator

A runnable FastAPI application for **baby names**, **business names**, and **sports-team names**. It uses LangChain structured output plus a LangGraph loop:

`generate → deterministic validation → LLM critique → refine → rank`

Hard rules (length, prefix/suffix, required/excluded text, symbols, duplicates, and count) are enforced in Python. The LLM handles creative generation and soft-quality review.

## Features

- Exactly three supported name categories
- Shared and category-specific constraints
- Provider selection: OpenAI, Azure OpenAI, Anthropic, or Google Gemini
- Pydantic structured outputs
- Bounded self-refinement (0–5 iterations)
- Honest partial results when constraints cannot be met
- REST API, Swagger docs, and a small responsive web UI
- Exact LLM prompts and their outputs appended to `llm_prompts.jsonl` as JSONL records
- Unit, API, validator, and LangGraph workflow tests
- Docker support

## Quick start

### 1. Create an environment

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
```

### 2. Configure the model

```bash
cp .env.example .env
```

The default is OpenAI `gpt-4o-mini`. Set `LLM_API_KEY` in `.env`. For Azure OpenAI, set
`LLM_PROVIDER=azure_openai` plus `AZURE_OPENAI_ENDPOINT` and `AZURE_OPENAI_DEPLOYMENT`.

For Anthropic, install the matching extra first:

```bash
pip install -e '.[anthropic,dev]'
```

Then set `LLM_PROVIDER` and `LLM_MODEL` in `.env`.

### 3. Run

```bash
uvicorn app.main:app --reload
```

Open:

- Web UI: http://localhost:8000
- Swagger: http://localhost:8000/docs
- Health: http://localhost:8000/health

## Example API call

```bash
curl -X POST http://localhost:8000/v1/names/generate \
  -H 'Content-Type: application/json' \
  -d '{
    "name_type": "business",
    "count": 5,
    "constraints": {
      "language": "English",
      "industry": "cybersecurity",
      "style": ["modern", "trustworthy"],
      "max_words": 2,
      "max_characters": 18,
      "starts_with": "S",
      "excluded_words": ["secure", "global"]
    },
    "max_refinement_iterations": 2
  }'
```

## Docker

```bash
cp .env.example .env
# Edit .env and set the API key
docker compose up --build
```

## Tests and lint

```bash
pytest
ruff check app tests
```

The tests use fake model responses and do not call a paid LLM API.

Prompt logs are written to `llm_prompts.jsonl` in the app's working directory. Each
generation, critique, and refinement call produces a `prompt` record and a `response`
record sharing the same `submission_id`, `stage`, and `iteration`. They include the full
request and model context; protect the file accordingly if requests contain sensitive information.

## Request fields

Common fields include `language`, `style`, `max_words`, `max_characters`, `starts_with`, `ends_with`, `must_include`, `excluded_words`, and `easy_to_pronounce`.
Generated names, meanings, and rationales follow `language`; fields such as `origin` influence the requested content but do not change the output language or script.

Category fields:

- Baby: `gender`, `origin`, `desired_meaning`, `sibling_names`, `unisex`
- Business: `industry`, `product_or_service`, `target_audience`, `brand_personality`, `geographic_association`
- Sports team: `sport`, `city_or_region`, `mascot`, `colors`, `tone`

See `/docs` for the generated schema.

## Production notes

- Put the service behind authentication and rate limiting.
- Use a secrets manager rather than committing `.env`.
- Add prompt/version, latency, token, and refinement metrics—but avoid logging sensitive family context by default.
- Generated names are not evidence of trademark, company-registration, domain, or league-name availability.
- Independently verify baby-name meanings and cultural origins.
