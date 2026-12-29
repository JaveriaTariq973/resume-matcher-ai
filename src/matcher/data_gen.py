"""Seeded synthetic data: candidates, jobs and application outcomes.
"""
import argparse
import json
import os
import random
from datetime import datetime, timedelta
from pathlib import Path

N_CANDIDATES = 300
N_JOBS = 60
N_OUTCOMES = 1200

# Fixed dates. datetime.now() would change the output on every run.
START = datetime(2026, 1, 1)
END = datetime(2026, 6, 30, 23, 59, 59)

DEFAULT_OUT = Path(__file__).resolve().parents[2] / "data" / "synthetic"

CITIES = ["Lahore", "Karachi", "Islamabad", "Rawalpindi", "Faisalabad",
          "Multan", "Peshawar", "Quetta"]

# Canonical skill
SKILLS = {
    "Python": ["Python", "python ", "PYTHON", "Python3"],
    "JavaScript": ["JavaScript", "javascript", "JS", "Javascript "],
    "Node.js": ["Node.js", "NodeJS", "node js", "Node"],
    "React": ["React", "ReactJS", "react.js"],
    "SQL": ["SQL", "sql", " Sql"],
    "PostgreSQL": ["PostgreSQL", "Postgres", "postgresql"],
    "Machine Learning": ["Machine Learning", "ML", "machine learning"],
    "FastAPI": ["FastAPI", "fastapi", "Fast API"],
    "Docker": ["Docker", "docker ", "DOCKER"],
    "Git": ["Git", "git", "GIT "],
    "Java": ["Java", "java ", "JAVA"],
    "AWS": ["AWS", "aws", "Amazon Web Services"],
    "HTML/CSS": ["HTML/CSS", "html, css", "HTML & CSS"],
    "Excel": ["Excel", "MS Excel", "excel "],
}
SKILL_NAMES = list(SKILLS)  # a list keeps a fixed order (a set would not)

JOB_TITLES = {
    "Backend Developer": ["Python", "Node.js", "SQL", "PostgreSQL", "FastAPI", "Docker", "Git"],
    "Frontend Developer": ["JavaScript", "React", "HTML/CSS", "Git", "Node.js"],
    "ML Engineer": ["Python", "Machine Learning", "SQL", "Docker", "AWS", "FastAPI"],
    "Data Analyst": ["SQL", "Excel", "Python", "PostgreSQL", "Machine Learning"],
    "Java Developer": ["Java", "SQL", "Git", "Docker", "AWS"],
}


def _timestamp(rng, start, end):
    seconds = int((end - start).total_seconds())
    return start + timedelta(seconds=rng.randint(0, seconds))


def _make_candidates(rng):
    candidates, truth = [], {}
    for i in range(1, N_CANDIDATES + 1):
        cid = f"C{i:04d}"
        city = rng.choice(CITIES)
        level = rng.random()
        if level < 0.25:  # fresh grad / sparse profile
            years, count = 0, rng.randint(0, 3)
        elif level < 0.75:  # junior / mid
            years, count = rng.randint(1, 4), rng.randint(2, 6)
        else:  # senior
            years, count = rng.randint(5, 12), rng.randint(4, 8)

        skills = rng.sample(SKILL_NAMES, count)
        raw = [rng.choice(SKILLS[s]) for s in skills]

        if not raw:
            text = f"Fresh graduate from {city}, looking for a first opportunity."
        elif years == 0:
            text = f"Fresh graduate from {city}. Coursework and projects in {', '.join(raw)}."
        else:
            text = f"{years} years of experience. Based in {city}. Worked with {', '.join(raw)}."

        candidates.append({"candidate_id": cid, "city": city, "years_exp": years,
                           "raw_skills": raw, "resume_text": text})
        truth[cid] = {"skills": skills, "years": years}  # clean copy, not saved
    return candidates, truth


def _make_jobs(rng):
    jobs = []
    for i in range(1, N_JOBS + 1):
        title = rng.choice(list(JOB_TITLES))
        pool = JOB_TITLES[title]
        required = rng.sample(pool, rng.randint(2, 3))
        others = [s for s in pool if s not in required]
        preferred = rng.sample(others, rng.randint(1, 2))
        # Post jobs in the first 5 months so people have time to apply
        created = _timestamp(rng, START, datetime(2026, 5, 31))
        jobs.append({"job_id": f"J{i:03d}", "title": title,
                     "required_skills": required, "preferred_skills": preferred,
                     "created_at": created.isoformat()})
    return jobs


def _make_outcomes(rng, truth, jobs):
    # Sampling from all possible pairs guarantees no duplicate application
    pairs = rng.sample(range(N_CANDIDATES * N_JOBS), N_OUTCOMES)
    candidate_ids = list(truth)
    outcomes = []
    for pair in pairs:
        c_index, j_index = divmod(pair, N_JOBS)
        cid, job = candidate_ids[c_index], jobs[j_index]
        person = truth[cid]

        required = job["required_skills"]
        preferred = job["preferred_skills"]
        req_match = sum(s in person["skills"] for s in required) / len(required)
        pref_match = sum(s in person["skills"] for s in preferred) / len(preferred)

        # Better match -> higher chance of shortlist, with some randomness
        chance = 0.05 + 0.55 * req_match + 0.15 * pref_match + 0.02 * min(person["years"], 8)
        applied = _timestamp(rng, datetime.fromisoformat(job["created_at"]), END)
        outcomes.append({"candidate_id": cid, "job_id": job["job_id"],
                         "applied_at": applied.isoformat(),
                         "shortlisted": int(rng.random() < chance)})

    outcomes.sort(key=lambda o: (o["applied_at"], o["candidate_id"], o["job_id"]))
    return outcomes


def generate_dataset(seed=42):
    """Return a dict with 'candidates', 'jobs' and 'outcomes' lists."""
    rng = random.Random(seed)  # private generator: other code cannot disturb it
    candidates, truth = _make_candidates(rng)
    jobs = _make_jobs(rng)
    outcomes = _make_outcomes(rng, truth, jobs)
    return {"candidates": candidates, "jobs": jobs, "outcomes": outcomes}


def write_dataset(dataset, out_dir=DEFAULT_OUT):
    """Write one JSONL file per list (one JSON object per line)."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, rows in dataset.items():
        # newline="\n" stops Windows from writing \r\n (keeps bytes identical)
        with open(out_dir / f"{name}.jsonl", "w", encoding="utf-8", newline="\n") as f:
            for row in rows:
                f.write(json.dumps(row) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=int(os.getenv("DATA_SEED", "42")))
    parser.add_argument("--out", default=DEFAULT_OUT)
    args = parser.parse_args()

    dataset = generate_dataset(args.seed)
    write_dataset(dataset, args.out)
    for name, rows in dataset.items():
        print(f"{name}: {len(rows)}")
    print(f"seed={args.seed}, saved to {args.out}")


if __name__ == "__main__":
    main()
