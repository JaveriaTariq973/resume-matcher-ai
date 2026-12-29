from datetime import datetime

from matcher.data_gen import END, START, generate_dataset, write_dataset


def test_same_seed_gives_same_data():
    assert generate_dataset(seed=42) == generate_dataset(seed=42)


def test_same_seed_gives_byte_identical_files(tmp_path):
    write_dataset(generate_dataset(seed=42), tmp_path / "run1")
    write_dataset(generate_dataset(seed=42), tmp_path / "run2")
    for name in ("candidates", "jobs", "outcomes"):
        first = (tmp_path / "run1" / f"{name}.jsonl").read_bytes()
        second = (tmp_path / "run2" / f"{name}.jsonl").read_bytes()
        assert first == second


def test_different_seed_gives_different_data():
    assert generate_dataset(seed=42) != generate_dataset(seed=7)


def test_counts():
    data = generate_dataset(seed=42)
    assert len(data["candidates"]) == 300
    assert len(data["jobs"]) == 60
    assert len(data["outcomes"]) == 1200


def test_outcomes_are_valid():
    data = generate_dataset(seed=42)
    candidate_ids = {c["candidate_id"] for c in data["candidates"]}
    job_dates = {j["job_id"]: j["created_at"] for j in data["jobs"]}
    pairs = set()
    for o in data["outcomes"]:
        assert o["candidate_id"] in candidate_ids
        assert o["job_id"] in job_dates
        assert o["shortlisted"] in (0, 1)
        applied = datetime.fromisoformat(o["applied_at"])
        assert START <= applied <= END
        assert applied >= datetime.fromisoformat(job_dates[o["job_id"]])
        pairs.add((o["candidate_id"], o["job_id"]))
    assert len(pairs) == 1200  # no duplicate applications


def test_data_is_messy_on_purpose():
    candidates = generate_dataset(seed=42)["candidates"]
    skills = {s for c in candidates for s in c["raw_skills"]}
    assert {"Python", "python ", "Node.js", "NodeJS"} <= skills
    assert any(c["years_exp"] == 0 for c in candidates)
    assert any(not c["raw_skills"] for c in candidates)
