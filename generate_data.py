"""
Data generation script for Canadian IT Job Market Analysis Dashboard.
Run this script once to create jobs.csv before launching the dashboard.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

random.seed(42)
np.random.seed(42)

# ─── Data Pools ──────────────────────────────────────────────────────────────

COMPANIES = [
    'Shopify', 'RBC', 'TD Bank', 'Scotiabank', 'OpenText', 'IBM Canada',
    'Deloitte', 'Bell Canada', 'TELUS', 'CGI Group', 'Amazon Canada',
    'Microsoft Canada', 'Google Canada', 'Manulife', 'Sun Life Financial',
    'BMO Financial', 'CIBC', 'Accenture', 'Capgemini', 'Infosys Canada',
    'SAP Canada', 'Oracle Canada', 'Salesforce Canada', 'Hootsuite',
    'D2L Corporation', 'Lightspeed Commerce', 'Kinaxis'
]

JOB_TITLES = [
    'Software Developer', 'Python Developer', 'Data Analyst',
    'Full Stack Developer', 'Backend Developer', 'Frontend Developer',
    'DevOps Engineer', 'Machine Learning Engineer', 'Data Engineer',
    'Cloud Architect', 'QA Engineer', 'Business Analyst',
    'Database Administrator', 'Cybersecurity Analyst', 'Mobile Developer',
    'Software Engineer', 'Data Scientist', 'Systems Analyst',
    'Cloud Developer', 'Platform Engineer'
]

CITIES_PROVINCES = {
    'Toronto':     'ON',
    'Vancouver':   'BC',
    'Montreal':    'QC',
    'Calgary':     'AB',
    'Ottawa':      'ON',
    'Edmonton':    'AB',
    'Waterloo':    'ON',
    'Mississauga': 'ON',
    'Victoria':    'BC',
    'Winnipeg':    'MB',
}

CITY_WEIGHTS = [0.30, 0.18, 0.12, 0.10, 0.10, 0.07, 0.05, 0.04, 0.02, 0.02]

EXPERIENCE_LEVELS  = ['Junior', 'Mid-Level', 'Senior']
EXPERIENCE_WEIGHTS = [0.30, 0.45, 0.25]

REMOTE_OPTIONS = ['Yes', 'No', 'Hybrid']
REMOTE_WEIGHTS = [0.28, 0.38, 0.34]

SALARY_RANGES = {
    'Junior':    (55_000,  82_000),
    'Mid-Level': (80_000, 118_000),
    'Senior':   (115_000, 175_000),
}

CITY_BONUS = {
    'Toronto': 8_000, 'Vancouver': 6_000, 'Waterloo': 4_000,
    'Ottawa': 3_000,  'Mississauga': 5_000, 'Calgary': 2_000,
    'Montreal': 1_000, 'Edmonton': 1_000, 'Victoria': 1_000, 'Winnipeg': 0,
}

# Primary and optional skills per job title
JOB_SKILL_PROFILES = {
    'Python Developer':       (['Python', 'Django', 'Flask', 'SQL', 'PostgreSQL', 'Git', 'Docker', 'REST API'],
                               ['FastAPI', 'AWS', 'Redis', 'Linux', 'Celery']),
    'Data Analyst':           (['SQL', 'Python', 'Pandas', 'NumPy', 'Tableau', 'Power BI', 'Excel'],
                               ['R', 'Spark', 'Looker', 'dbt', 'PostgreSQL', 'Git']),
    'Full Stack Developer':   (['JavaScript', 'TypeScript', 'React', 'Node.js', 'SQL', 'HTML/CSS', 'Git'],
                               ['Vue.js', 'PostgreSQL', 'Docker', 'AWS', 'Next.js', 'Redux']),
    'Backend Developer':      (['Java', 'Python', 'SQL', 'REST API', 'Docker', 'Git', 'Spring Boot'],
                               ['Kubernetes', 'AWS', 'Redis', 'Microservices', 'PostgreSQL']),
    'Frontend Developer':     (['JavaScript', 'TypeScript', 'React', 'HTML/CSS', 'Git', 'Next.js'],
                               ['Vue.js', 'Angular', 'Redux', 'Sass', 'Node.js', 'Figma']),
    'DevOps Engineer':        (['Docker', 'Kubernetes', 'AWS', 'CI/CD', 'Linux', 'Terraform', 'Git'],
                               ['Azure', 'GCP', 'Ansible', 'Jenkins', 'Python', 'Helm']),
    'Machine Learning Engineer': (['Python', 'TensorFlow', 'PyTorch', 'Scikit-learn', 'SQL', 'Pandas', 'Git'],
                                  ['AWS', 'Docker', 'Spark', 'Deep Learning', 'NLP', 'NumPy']),
    'Data Engineer':          (['Python', 'SQL', 'Spark', 'AWS', 'Docker', 'Git', 'Airflow'],
                               ['Scala', 'Kafka', 'dbt', 'GCP', 'PostgreSQL', 'Hadoop']),
    'Cloud Architect':        (['AWS', 'Azure', 'GCP', 'Terraform', 'Docker', 'Kubernetes', 'Linux'],
                               ['Python', 'Ansible', 'Helm', 'CI/CD', 'Microservices']),
    'Software Developer':     (['Java', 'Python', 'SQL', 'Git', 'REST API', 'Agile'],
                               ['C#', 'Docker', 'AWS', 'PostgreSQL', 'Scrum']),
    'Software Engineer':      (['Java', 'Go', 'SQL', 'Git', 'Agile', 'REST API', 'Docker'],
                               ['Kubernetes', 'AWS', 'C++', 'Microservices', 'Python']),
    'QA Engineer':            (['Python', 'Selenium', 'SQL', 'Git', 'Jira', 'TDD'],
                               ['Java', 'REST API', 'Docker', 'Postman', 'CI/CD', 'Agile']),
    'Business Analyst':       (['SQL', 'Excel', 'Tableau', 'Power BI', 'Agile', 'Jira', 'Scrum'],
                               ['Python', 'Confluence', 'Looker', 'dbt', 'JIRA']),
    'Database Administrator': (['SQL', 'PostgreSQL', 'MySQL', 'MongoDB', 'Linux', 'Git'],
                               ['Python', 'AWS', 'Azure', 'Redis', 'Oracle', 'Performance Tuning']),
    'Cybersecurity Analyst':  (['Python', 'Linux', 'SQL', 'Network Security', 'SIEM', 'Git'],
                               ['AWS', 'Docker', 'Splunk', 'Incident Response', 'Penetration Testing']),
    'Mobile Developer':       (['Swift', 'Kotlin', 'React', 'Git', 'REST API', 'TypeScript'],
                               ['Firebase', 'AWS', 'Java', 'Node.js', 'iOS SDK']),
    'Data Scientist':         (['Python', 'Machine Learning', 'TensorFlow', 'SQL', 'Pandas', 'NumPy', 'Scikit-learn'],
                               ['PyTorch', 'Spark', 'R', 'Deep Learning', 'NLP', 'Tableau']),
    'Systems Analyst':        (['SQL', 'Java', 'Python', 'Agile', 'REST API', 'Jira'],
                               ['C#', 'Oracle', 'Confluence', 'Scrum', 'ITIL']),
    'Cloud Developer':        (['AWS', 'Python', 'Docker', 'Terraform', 'CI/CD', 'Git', 'REST API'],
                               ['Azure', 'GCP', 'Kubernetes', 'Serverless', 'Microservices']),
    'Platform Engineer':      (['Kubernetes', 'Docker', 'AWS', 'Terraform', 'CI/CD', 'Linux', 'Git'],
                               ['GCP', 'Ansible', 'Helm', 'Python', 'Prometheus', 'Grafana']),
}


def get_skills(job_title: str, n_primary: int = 4, n_optional: int = 2) -> str:
    """Return a comma-separated skill string for the given job title."""
    primary, optional = JOB_SKILL_PROFILES.get(
        job_title,
        (['Python', 'SQL', 'Git', 'Agile', 'REST API'], ['Docker', 'AWS'])
    )
    chosen = random.sample(primary, min(n_primary, len(primary))) + \
             random.sample(optional, min(n_optional, len(optional)))
    # Deduplicate while preserving order
    seen, unique = set(), []
    for s in chosen:
        if s not in seen:
            seen.add(s)
            unique.append(s)
    return ', '.join(unique[:7])


def generate_dataset(n: int = 350) -> pd.DataFrame:
    """Generate n synthetic Canadian IT job posting records."""
    cities  = list(CITIES_PROVINCES.keys())
    end_dt  = datetime(2026, 6, 11)

    records = []
    for _ in range(n):
        title    = random.choice(JOB_TITLES)
        company  = random.choice(COMPANIES)
        city     = random.choices(cities, weights=CITY_WEIGHTS, k=1)[0]
        province = CITIES_PROVINCES[city]
        exp      = random.choices(EXPERIENCE_LEVELS, weights=EXPERIENCE_WEIGHTS, k=1)[0]

        sal_lo, sal_hi = SALARY_RANGES[exp]
        bonus  = CITY_BONUS.get(city, 0)
        salary = round(random.randint(sal_lo + bonus, sal_hi + bonus) / 1_000) * 1_000

        remote = random.choices(REMOTE_OPTIONS, weights=REMOTE_WEIGHTS, k=1)[0]
        # Senior roles skew remote/hybrid
        if exp == 'Senior' and random.random() > 0.55:
            remote = random.choice(['Yes', 'Hybrid'])

        skills       = get_skills(title)
        posting_date = (end_dt - timedelta(days=random.randint(0, 90))).strftime('%Y-%m-%d')

        records.append({
            'Job_Title':        title,
            'Company':          company,
            'City':             city,
            'Province':         province,
            'Salary':           salary,
            'Remote':           remote,
            'Experience_Level': exp,
            'Skills':           skills,
            'Posting_Date':     posting_date,
        })

    return pd.DataFrame(records)


if __name__ == '__main__':
    print("Generating Canadian IT Job Market dataset …")
    df = generate_dataset(350)
    df.to_csv('jobs.csv', index=False)
    print(f"  OK {len(df)} records written to jobs.csv")
    print(f"  Cities     : {', '.join(sorted(df['City'].unique()))}")
    print(f"  Companies  : {df['Company'].nunique()} unique")
    print(f"  Salary     : ${df['Salary'].min():,} - ${df['Salary'].max():,}")
    print(f"  Avg salary : ${df['Salary'].mean():,.0f}")
    print(f"  Remote     : {(df['Remote'] == 'Yes').sum()} fully remote")
    print(f"  Hybrid     : {(df['Remote'] == 'Hybrid').sum()} hybrid")
