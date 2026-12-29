# resume-matcher-ai

Reproducible synthetic data for a resume-job matcher. Runs on a normal CPU, no API keys. All data is fake.

## Setup (3 steps, Python 3.10+)

1. Create and activate a virtual environment
   - Windows: `python -m venv .venv` then `.venv\Scripts\activate`
   - macOS/Linux: `python3 -m venv .venv` then `source .venv/bin/activate`
2. Install: `pip install -r requirements.txt`
3. Generate and test: `python -m matcher.data_gen` then `pytest -v`

## Sample output

```
candidates: 300
jobs: 60
outcomes: 1200
```

## Data (`data/synthetic/`)

| File | Rows | Fields |
|---|---|---|
| candidates.jsonl | 300 | candidate_id, city, years_exp, raw_skills, resume_text |
| jobs.jsonl | 60 | job_id, title, required_skills, preferred_skills, created_at |
| outcomes.jsonl | 1200 | candidate_id, job_id, applied_at, shortlisted |

- Timestamps span January to June 2026.
- Skills are messy on purpose (casing, spaces, aliases); some profiles are fresh grads or have no skills.
- `shortlisted` is simulated from skill overlap, experience and random noise.

## Reproducibility

A private `random.Random(seed)`, fixed dates, and UTF-8 with `\n` line endings give identical files for the same seed. Tests check this.
