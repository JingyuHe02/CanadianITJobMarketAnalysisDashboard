"""
fetch_real_data.py
------------------
Fetches REAL Canadian IT job postings from the Adzuna API and saves
them as jobs.csv for the dashboard.

SECURITY: Keep APP_ID and APP_KEY out of GitHub.
Add this file to .gitignore, or move credentials to a .env file.

Get your own free credentials at: https://api.adzuna.com/
Free tier: 1,000 API requests / month

Run:
    python fetch_real_data.py
"""

import re
import time
from datetime import datetime

import pandas as pd
import requests

# ── Adzuna API credentials ────────────────────────────────────────────────────
APP_ID  = "e2b8edfb"
APP_KEY = "e5338a8d69e7efd855aefdf6d66be904"

BASE_URL = "https://api.adzuna.com/v1/api/jobs/ca/search/{page}"

# ── Search configuration ───────────────────────────────────────────────────────
SEARCH_TERMS = [
    "Python Developer",
    "Software Developer",
    "Data Analyst",
    "Full Stack Developer",
    "DevOps Engineer",
    "Machine Learning Engineer",
    "Data Engineer",
    "Software Engineer",
    "Backend Developer",
    "Cloud Developer",
]

CITIES = ["Toronto", "Vancouver", "Montreal", "Calgary", "Ottawa", "Edmonton"]

# ── Geography helpers ─────────────────────────────────────────────────────────
CITY_PROVINCE = {
    "Toronto": "ON",    "Mississauga": "ON", "Ottawa":      "ON", "Hamilton":   "ON",
    "Waterloo": "ON",   "Brampton":    "ON",
    "Vancouver": "BC",  "Victoria":    "BC", "Burnaby":     "BC", "Surrey":     "BC",
    "Montreal":  "QC",  "Montréal":    "QC", "Quebec City": "QC",
    "Calgary":   "AB",  "Edmonton":    "AB",
    "Winnipeg":  "MB",
}

PROVINCE_ABBR = {
    "Ontario": "ON", "British Columbia": "BC", "Quebec": "QC",
    "Alberta": "AB", "Manitoba": "MB", "Saskatchewan": "SK",
    "Nova Scotia": "NS", "New Brunswick": "NB",
}

# ── Skills keyword list ────────────────────────────────────────────────────────
SKILL_KEYWORDS = [
    "Python", "Java", "JavaScript", "TypeScript", "Go", "C#", "Ruby",
    "Kotlin", "Swift", "Scala", "C++", "PHP", "Rust",
    "React", "Angular", "Vue.js", "Next.js", "Node.js", "HTML/CSS",
    "Django", "Flask", "FastAPI", "Spring Boot", ".NET", "Express.js",
    "SQL", "PostgreSQL", "MySQL", "MongoDB", "Redis", "Oracle", "SQLite",
    "AWS", "Azure", "GCP", "Docker", "Kubernetes", "Terraform", "Linux",
    "Git", "CI/CD", "Jenkins", "Ansible", "Helm", "Prometheus",
    "Pandas", "NumPy", "Spark", "Hadoop", "Airflow", "Kafka", "dbt",
    "Machine Learning", "TensorFlow", "PyTorch", "Scikit-learn", "NLP",
    "Tableau", "Power BI", "R", "Looker", "Excel",
    "Agile", "Scrum", "Jira", "REST API", "Microservices", "GraphQL",
]

# Fallback salary when not provided, by experience level
FALLBACK_SALARY = {
    "Junior":    65_000,
    "Mid-Level": 90_000,
    "Senior":   120_000,
}


# ── Parsing helpers ───────────────────────────────────────────────────────────

def extract_skills(description: str, max_skills: int = 7) -> str:
    """Return comma-separated skills found in the job description."""
    text_lower = description.lower()
    found = []
    for skill in SKILL_KEYWORDS:
        if skill.lower() in text_lower:
            found.append(skill)
        if len(found) >= max_skills:
            break
    return ", ".join(found) if found else "Python, SQL, Git, Agile"


def detect_experience(title: str, description: str) -> str:
    text = (title + " " + description[:500]).lower()
    if any(w in text for w in ["senior", "sr.", "lead", "principal", "staff", "architect", "manager"]):
        return "Senior"
    if any(w in text for w in ["junior", "jr.", "entry", "graduate", "intern", "new grad", "0-2"]):
        return "Junior"
    return "Mid-Level"


def detect_remote(title: str, description: str) -> str:
    text = (title + " " + description[:500]).lower()
    if any(p in text for p in ["fully remote", "100% remote", "work from anywhere", "remote-first"]):
        return "Yes"
    if "hybrid" in text:
        return "Hybrid"
    if "remote" in text:
        return "Yes"
    return "No"


def parse_location(location_data: dict) -> tuple:
    """Return (city, province_abbr) from Adzuna location object."""
    area    = location_data.get("area", [])
    display = location_data.get("display_name", "")

    # area is hierarchical: [Country, Province?, City?]
    for place in reversed(area):
        if place in CITY_PROVINCE:
            return place, CITY_PROVINCE[place]

    # Fall back to scanning the display string
    for prov_name, abbr in PROVINCE_ABBR.items():
        if prov_name in display:
            for city in CITY_PROVINCE:
                if city in display:
                    return city, abbr
            return display.split(",")[0].strip(), abbr

    return "Toronto", "ON"


def parse_salary(raw: dict) -> int | None:
    """Return mid-point salary if available, else None."""
    lo = raw.get("salary_min")
    hi = raw.get("salary_max")
    if lo and hi:
        mid = (lo + hi) / 2
    elif lo:
        mid = lo
    elif hi:
        mid = hi
    else:
        return None
    rounded = round(mid / 1_000) * 1_000
    # Sanity-check: keep only plausible Canadian IT salaries
    return rounded if 30_000 <= rounded <= 300_000 else None


def parse_job(raw: dict) -> dict | None:
    """Convert one Adzuna API result into a dashboard-compatible row."""
    title   = raw.get("title", "").strip()[:80]
    company = raw.get("company", {}).get("display_name", "Unknown")
    desc    = raw.get("description", "")
    created = raw.get("created", "")[:10]

    if not title or not company:
        return None

    city, province = parse_location(raw.get("location", {}))
    salary         = parse_salary(raw)
    experience     = detect_experience(title, desc)
    remote         = detect_remote(title, desc)
    skills         = extract_skills(desc)

    return {
        "Job_Title":        title,
        "Company":          company,
        "City":             city,
        "Province":         province,
        "Salary":           salary,
        "Remote":           remote,
        "Experience_Level": experience,
        "Skills":           skills,
        "Posting_Date":     created or datetime.now().strftime("%Y-%m-%d"),
    }


# ── API calls ─────────────────────────────────────────────────────────────────

def fetch_page(search_term: str, city: str, page: int = 1) -> list:
    """Fetch one page (up to 50 results) from the Adzuna Canada endpoint."""
    params = {
        "app_id":                 APP_ID,
        "app_key":                APP_KEY,
        "results_per_page":       50,
        "what":                   search_term,
        "where":                  city,
        "content-type":           "application/json",
        "salary_include_unknown": 1,
    }
    try:
        r = requests.get(BASE_URL.format(page=page), params=params, timeout=20)
        r.raise_for_status()
        return r.json().get("results", [])
    except requests.exceptions.HTTPError as e:
        print(f"  HTTP {r.status_code} — {e}")
        return []
    except Exception as e:
        print(f"  Error: {e}")
        return []


# ── Main ───────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 60)
    print("  Fetching real Canadian IT jobs from Adzuna API")
    print("=" * 60)

    rows, seen_ids = [], set()

    for term in SEARCH_TERMS:
        for city in CITIES:
            print(f"  {term:30s} | {city:12s} ...", end="", flush=True)
            results = fetch_page(term, city, page=1)
            added = 0
            for raw in results:
                job_id = raw.get("id")
                if not job_id or job_id in seen_ids:
                    continue
                seen_ids.add(job_id)
                row = parse_job(raw)
                if row:
                    rows.append(row)
                    added += 1
            print(f" +{added}")
            time.sleep(0.35)   # stay well under rate limits

    df = pd.DataFrame(rows)
    print(f"\nTotal unique jobs fetched: {len(df)}")

    # Fill missing salaries with experience-level medians
    df["Salary"] = df.apply(
        lambda r: r["Salary"] if pd.notna(r["Salary"]) else FALLBACK_SALARY[r["Experience_Level"]],
        axis=1,
    )
    df["Salary"] = pd.to_numeric(df["Salary"], errors="coerce").fillna(90_000).astype(int)

    # Normalise city names (remove accents for consistency)
    df["City"] = df["City"].str.replace("Montréal", "Montreal", regex=False)
    df["City"] = df["City"].str.replace("Québec", "Quebec", regex=False)

    # Keep only rows with known Canadian provinces
    known = set(CITY_PROVINCE.values())
    df = df[df["Province"].isin(known)].reset_index(drop=True)

    df.to_csv("jobs.csv", index=False)

    print(f"Saved     : {len(df)} rows to jobs.csv")
    print(f"Salary    : ${df['Salary'].min():,} – ${df['Salary'].max():,}")
    print(f"Cities    : {', '.join(sorted(df['City'].unique()))}")
    print(f"Companies : {df['Company'].nunique()} unique")
    print(f"\nDone!  Run:  streamlit run app.py")
