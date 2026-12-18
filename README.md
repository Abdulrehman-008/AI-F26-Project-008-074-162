# Text-to-SQL Data Analyst Agent (AI-F26-Project-008-074-162)

Ask questions about a database in plain English. The agent writes SQL with an LLM, checks it with
read-only safety rules, runs it, retries up to 3 times on errors, then shows a table / chart,
a short summary, and saves a CSV, PNG chart and query log.

## Setup
```bash
pip install -r requirements.txt
cp .env.example .env      # then put your OPENROUTER_API_KEY in .env
python main.py            # creates sales.db on first run and starts the prompt
```
Free key: https://openrouter.ai (the default model in `.env.example` is a free one).
Without a key the agent runs in **offline fallback mode** and answers the built-in demo questions.

## Try these
- Which 5 products earned the most revenue?
- Show monthly revenue
- How many customers do we have in each city?
- What is the total revenue?

Commands: `schema`, `help`, `exit`. Run `python tests_demo.py` for a self-test (no key needed).

## Structure
| File | Purpose | Milestone |
|---|---|---|
| `agent/db_setup.py`, `agent/schema.py` | sample `sales.db`, PRAGMA schema + sample rows | 1 |
| `agent/llm.py` | prompt builder, SQL generator, summary (OpenRouter) | 2 |
| `agent/validator.py`, `agent/core.py` | SELECT-only validator, runner, 3-attempt retry loop | 3 |
| `agent/output.py`, `main.py`, `agent/fallback.py` | result-shape output, charts, CSV, log, CLI, offline fallback | 4 |

## Safety
Single statement only, `SELECT`/`WITH` only, forbidden keywords blocked, unknown tables rejected,
and the database is opened in read-only mode as a second layer. `.env` is git-ignored.
