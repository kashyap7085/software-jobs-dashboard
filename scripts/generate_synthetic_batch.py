"""Generate a deterministic synthetic raw batch. Standard library only.

Run from the project root:  python scripts/generate_synthetic_batch.py
The same seed always produces the same file and hash. The script refuses to
overwrite an existing file, because raw batches are immutable.
"""

import csv
import hashlib
import random
import sys
from datetime import date, timedelta
from pathlib import Path

SEED = 20261214
ROWS = 60_000
EXACT_DUPLICATES = 600
OUT = Path("data/raw/2026-12-31_synthetic.csv")

COLUMNS = [
    "job_id", "posted_date", "job_title", "company", "city", "state", "work_setup",
    "experience_level", "skills", "min_salary", "max_salary", "salary_period", "source",
]

# Software developer median from BLS May 2025 wage data: $135,980.
BASE_MEDIAN = 135_980
LEVEL_MULT = {"Entry": (0.70, 0.12), "Mid": (0.95, 0.14), "Senior": (1.25, 0.14), "Lead/Manager": (1.55, 0.16)}
LEVEL_WEIGHT = {"Entry": 0.22, "Mid": 0.38, "Senior": 0.28, "Lead/Manager": 0.12}
YEAR_VOLUME = {2021: 1.00, 2022: 0.95, 2023: 0.70, 2024: 0.62, 2025: 0.68, 2026: 0.74}
REMOTE_SHARE = {2021: 0.55, 2022: 0.40, 2023: 0.32, 2024: 0.28, 2025: 0.27, 2026: 0.26}
SALARY_INDEX = {2021: 0.95, 2022: 1.00, 2023: 1.03, 2024: 1.07, 2025: 1.11, 2026: 1.15}

TITLES = {
    "Software Engineer": (0.22, ["Python", "Java", "Git", "SQL", "Docker", "AWS"]),
    "Backend Developer": (0.12, ["Java", "Python", "Go", "SQL", "Docker", "Kafka"]),
    "Frontend Developer": (0.10, ["JavaScript", "React", "TypeScript", "CSS", "Vue"]),
    "Full Stack Developer": (0.10, ["JavaScript", "React", "Node.js", "SQL", "AWS"]),
    "Data Engineer": (0.08, ["Python", "SQL", "Spark", "Airflow", "AWS", "dbt"]),
    "DevOps Engineer": (0.07, ["Kubernetes", "Terraform", "AWS", "Docker", "Linux"]),
    "Cloud Engineer": (0.06, ["AWS", "Azure", "Terraform", "Kubernetes", "Python"]),
    "ML Engineer": (0.05, ["Python", "PyTorch", "TensorFlow", "SQL", "AWS", "LLMs"]),
    "QA Engineer": (0.05, ["Selenium", "Python", "Java", "SQL", "CI/CD"]),
    "Mobile Developer": (0.05, ["Swift", "Kotlin", "React Native", "Java", "Git"]),
    "Security Engineer": (0.03, ["Python", "Linux", "AWS", "Threat Modeling", "Go"]),
    "Engineering Manager": (0.02, ["Agile", "System Design", "Java", "Python", "AWS"]),
}

CITIES = [
    ("San Francisco", "CA", 1.35), ("New York", "NY", 1.30), ("Seattle", "WA", 1.25),
    ("Austin", "TX", 1.05), ("Boston", "MA", 1.15), ("Chicago", "IL", 1.00),
    ("Denver", "CO", 1.00), ("Atlanta", "GA", 0.95), ("Raleigh", "NC", 0.95),
    ("Dallas", "TX", 1.02), ("Phoenix", "AZ", 0.95), ("Minneapolis", "MN", 0.98),
    ("Remote", "US", 1.00),
]

CITY_VARIANTS = {
    "San Francisco": ["San Francisco", "san francisco", "SF", "San Fran"],
    "New York": ["New York", "NYC", "new york"],
    "Seattle": ["Seattle", "seattle"],
    "Austin": ["Austin", "austin", "Austin, TX"],
    "Boston": ["Boston", "boston"],
    "Chicago": ["Chicago", "chicago", "Chcago"],
    "Denver": ["Denver", "denver"],
    "Atlanta": ["Atlanta", "ATL"],
    "Raleigh": ["Raleigh", "Raleigh-Durham"],
    "Dallas": ["Dallas", "Dallas-Fort Worth"],
    "Phoenix": ["Phoenix", "phoenix"],
    "Minneapolis": ["Minneapolis", "Minneapolis-St Paul"],
    "Remote": ["Remote", "remote"],
}


def format_date(d: date, rng: random.Random) -> str:
    """Mix of formats. Day-first (dd-mm-yyyy) and month-first (mm/dd/yyyy) are each used
    consistently, so the batch passes the per-batch date convention check."""
    roll = rng.random()
    if roll < 0.70:
        return d.isoformat()
    if roll < 0.80:
        return d.strftime("%m/%d/%Y")
    if roll < 0.90:
        return d.strftime("%d-%m-%Y")
    if roll < 0.95:
        return d.strftime("%d-%b-%y")
    return d.strftime("%b %d %Y")


def make_row(i: int, rng: random.Random) -> dict:
    year = rng.choices(list(YEAR_VOLUME), weights=list(YEAR_VOLUME.values()))[0]
    start = date(year, 1, 1)
    last = date(2026, 12, 10) if year == 2026 else date(year, 12, 31)
    posted = start + timedelta(days=rng.randint(0, (last - start).days))

    title = rng.choices(list(TITLES), weights=[w for w, _ in TITLES.values()])[0]
    level = rng.choices(list(LEVEL_WEIGHT), weights=list(LEVEL_WEIGHT.values()))[0]
    city, state, mult = rng.choice([c for c in CITIES if c[0] != "Remote"])

    roll = rng.random()
    if roll < REMOTE_SHARE[year] * 0.5:
        setup = "Remote"
    elif roll < REMOTE_SHARE[year] * 0.5 + 0.30:
        setup = "Hybrid"
    else:
        setup = "Onsite"
    if setup == "Remote" and rng.random() < 0.7:
        city, state = "Remote", "US"

    center, sd = LEVEL_MULT[level]
    mid = BASE_MEDIAN * center * mult * SALARY_INDEX[year] * rng.lognormvariate(0, sd)
    spread = mid * rng.uniform(0.08, 0.22)
    low = round((mid - spread / 2) / 1000) * 1000
    high = round((mid + spread / 2) / 1000) * 1000
    min_s = str(low) if rng.random() < 0.8 else f"{low:,}"
    max_s = str(high) if rng.random() < 0.9 else f"${high // 1000}k"
    if rng.random() < 0.02:
        min_s = f"{low / 2080:.2f}"  # hourly rate in the annual column
    if rng.random() < 0.006:
        max_s = str(high * 10)  # decimal-shift typo
    if rng.random() < 0.004:
        min_s, max_s = max_s, min_s  # reversed range
    if rng.random() < 0.03:
        min_s = rng.choice(["", "N/A"])
    if rng.random() < 0.02:
        max_s = ""

    title_text = title
    roll = rng.random()
    if roll < 0.02:
        title_text = title.lower()
    elif roll < 0.04:
        title_text = f"  {title}  "
    elif roll < 0.05 and "Engineer" in title:
        title_text = title.replace("Engineer", "Enginer")

    skills = rng.sample(TITLES[title][1], k=rng.randint(2, min(5, len(TITLES[title][1]))))
    skill_text = rng.choice(["; ", ", ", "|", " / "]).join(skills)
    if rng.random() < 0.02:
        skill_text = ""

    setup_text = setup
    if rng.random() < 0.02:
        setup_text = rng.choice(["Remot", "on-site", "Hybrid/Remote", "N/A"])

    company = "" if rng.random() < 0.03 else f"Company {rng.randint(1, 400):03d}"
    if rng.random() < 0.003:
        state = "XX"

    return {
        "job_id": f"S{i:06d}",
        "posted_date": format_date(posted, rng),
        "job_title": title_text,
        "company": company,
        "city": rng.choice(CITY_VARIANTS.get(city, [city])),
        "state": state,
        "work_setup": setup_text,
        "experience_level": level,
        "skills": skill_text,
        "min_salary": min_s,
        "max_salary": max_s,
        "salary_period": "Yearly",
        "source": rng.choice(["linkedin", "LinkedIn", "indeed", "Indeed ", "company_site"]),
    }


def main() -> int:
    if OUT.exists():
        print(f"Refusing to overwrite {OUT}. Raw batches are immutable.")
        return 1
    rng = random.Random(SEED)
    rows = [make_row(i, rng) for i in range(1, ROWS + 1)]
    rows += [dict(rng.choice(rows)) for _ in range(EXACT_DUPLICATES)]
    rng.shuffle(rows)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    print(f"Wrote {len(rows):,} rows to {OUT}")
    print(f"SHA-256: {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
