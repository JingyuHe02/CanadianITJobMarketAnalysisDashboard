# 🇨🇦 Canadian IT Job Market Analysis Dashboard

An interactive data analysis dashboard built with **Python** and **Streamlit**, designed as a portfolio project for a recent Computer Programming & Analysis graduate seeking Software Developer, Python Developer, or Data Analyst roles in Canada.

---

## 📌 Project Overview

This dashboard analyzes 350 simulated Canadian IT job postings across major cities including Toronto, Vancouver, Montreal, Calgary, Ottawa, and Edmonton. It provides actionable insights into salaries, in-demand skills, remote work trends, and top hiring companies — all through an interactive, filter-driven UI.

---

## ✨ Features

### 📊 KPI Cards
- Total job postings visible with current filters
- Average annual salary (CAD)
- Count and percentage of fully remote positions
- Number of unique companies currently hiring

### 💰 Salary Analysis
- Average salary by city (horizontal bar chart)
- Average salary by experience level (bar chart)
- Salary distribution box plots (Junior / Mid-Level / Senior)
- Top 5 highest-paying cities summary table with median and max salaries

### 🔧 Skills Analysis
- Top 10 most requested skills (horizontal bar chart)
- Skills frequency treemap (top 15 technologies)
- Heatmap of top skills demand by experience level
- Bubble chart showing skill demand by work type (Remote / Hybrid / On-site)

### 🏠 Remote Work Analysis
- Donut chart — Remote vs Hybrid vs On-site split
- Stacked bar chart — work type distribution by city
- Average salary comparison by work type
- Weekly remote posting trend line chart

### 🏢 Company Analysis
- Top 15 hiring companies by number of openings
- Top 10 highest-paying companies
- Scatter plot — company size (postings) vs average salary
- Experience level mix breakdown for top hiring companies

### 📋 Job Listings Table
- Full searchable and sortable job table
- Live search across title, company, city, and skills
- Download filtered results as CSV

### 🎯 Job Recommender
- Select your skills from 28 common technologies
- Filter by target experience level and work preference
- Set minimum number of skill matches required
- Match score histogram and top company chart
- Expandable detail cards for top 10 matching jobs

### 🎛️ Interactive Sidebar Filters
- City (multi-select)
- Experience Level (multi-select)
- Work Type — Remote / Hybrid / On-site (multi-select)
- Salary range slider (CAD)
- Company (multi-select)

All charts and tables update instantly when filters change.

---

## 📸 Screenshots

> *Add screenshots here after running the dashboard locally.*

| Section | Preview |
|---------|---------|
| KPI Cards & Salary | *(screenshot)* |
| Skills Heatmap | *(screenshot)* |
| Remote Work Trends | *(screenshot)* |
| Job Recommender | *(screenshot)* |

---

## 🛠️ Technologies Used

| Technology | Purpose |
|------------|---------|
| **Python 3.10+** | Core language |
| **Streamlit** | Dashboard framework & interactive UI |
| **Pandas** | Data loading, filtering, aggregation |
| **NumPy** | Numerical operations |
| **Plotly Express** | Interactive charts and visualizations |
| **Plotly Graph Objects** | Custom chart configurations |
| **Matplotlib** | Supporting visualization library |

---

## 📁 Project Structure

```
CanadianITJobMarketAnalysisDashboard/
│
├── app.py               # Main Streamlit dashboard application
├── generate_data.py     # Script to generate the synthetic jobs.csv dataset
├── jobs.csv             # 350 synthetic Canadian IT job postings
├── requirements.txt     # Python package dependencies
└── README.md            # Project documentation (this file)
```

---

## 🚀 Installation & Setup

### Prerequisites
- Python 3.10 or higher
- pip (Python package manager)

### Step 1 — Clone or download the project

```bash
git clone https://github.com/your-username/CanadianITJobMarketAnalysisDashboard.git
cd CanadianITJobMarketAnalysisDashboard
```

### Step 2 — (Optional) Create a virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4 — Generate the dataset

> Skip this step if `jobs.csv` is already present in the project folder.

```bash
python generate_data.py
```

### Step 5 — Launch the dashboard

```bash
streamlit run app.py
```

The dashboard will open automatically in your default browser at **http://localhost:8501**.

---

## 📊 Dataset Details

`jobs.csv` contains **350 synthetic** Canadian IT job postings with the following columns:

| Column | Type | Description |
|--------|------|-------------|
| `Job_Title` | string | e.g. Python Developer, Data Analyst |
| `Company` | string | Real Canadian employer names |
| `City` | string | Toronto, Vancouver, Montreal, Calgary, Ottawa, Edmonton, etc. |
| `Province` | string | ON, BC, QC, AB, MB |
| `Salary` | integer | Annual salary in CAD (rounded to nearest $1,000) |
| `Remote` | string | `Yes`, `No`, or `Hybrid` |
| `Experience_Level` | string | `Junior`, `Mid-Level`, or `Senior` |
| `Skills` | string | Comma-separated list of required technologies |
| `Posting_Date` | date | Within the past 90 days |

> **Note:** All data is synthetically generated for portfolio demonstration purposes only. Salary figures are based on publicly available Canadian IT market data and do not represent any specific employer's compensation.

---

## 💡 Key Insights (Sample Findings)

- **Toronto** and **Vancouver** consistently show the highest average IT salaries in Canada
- **Python**, **SQL**, and **Git** are the most universally requested skills across all job titles
- **Senior** roles have a significantly higher proportion of remote and hybrid arrangements
- **Cloud technologies** (AWS, Docker, Kubernetes) appear prominently across DevOps, Backend, and Data Engineering roles

---

## 🤝 Contributing

This is a portfolio project. Feel free to fork it and customize the dataset or add new analysis sections. Pull requests for improvements are welcome.

---

## 📄 License

MIT License — free to use, modify, and distribute.

---

*Built with Python & Streamlit — Portfolio project by a Computer Programming & Analysis graduate*
