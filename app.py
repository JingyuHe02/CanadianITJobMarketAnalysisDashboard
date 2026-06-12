"""
Canadian IT Job Market Analysis Dashboard
=========================================
A portfolio project demonstrating data analysis, visualization, and
Streamlit skills for a Computer Programming & Analysis graduate.

Run with:  streamlit run app.py
"""

from collections import Counter

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ─── Page configuration (must be first Streamlit call) ───────────────────────
st.set_page_config(
    page_title="Canadian IT Job Market Dashboard",
    page_icon="🇨🇦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Global CSS ──────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
        /* Tighten up the top padding */
        .block-container { padding-top: 1.5rem; }

        /* Hide default Streamlit footer */
        footer { visibility: hidden; }

        /* Dashboard title */
        .dashboard-title {
            font-size: 2.4rem;
            font-weight: 700;
            text-align: center;
            background: linear-gradient(90deg, #1a73e8, #4fc3f7);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0.2rem;
        }
        .dashboard-subtitle {
            text-align: center;
            color: #888;
            font-size: 1rem;
            margin-bottom: 1.5rem;
        }

        /* Section divider */
        .section-title {
            font-size: 1.25rem;
            font-weight: 600;
            border-left: 4px solid #1a73e8;
            padding-left: 10px;
            margin: 1rem 0 0.75rem 0;
        }

        /* Job recommendation card */
        .job-card {
            background: #1e2130;
            border: 1px solid #2d3250;
            border-radius: 10px;
            padding: 14px 18px;
            margin-bottom: 10px;
        }
        .job-card h4 { margin: 0 0 6px 0; color: #4fc3f7; }
        .job-card p  { margin: 2px 0; font-size: 0.88rem; color: #aaa; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ─── Data loading ─────────────────────────────────────────────────────────────
@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv("jobs.csv")
    df["Posting_Date"] = pd.to_datetime(df["Posting_Date"])
    # Pre-parse skills into lists for efficient repeated use
    df["Skills_List"] = df["Skills"].str.split(r",\s*")
    return df


df = load_data()

# ─── Sidebar ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🇨🇦 IT Job Market")
    st.markdown("### Filters")
    st.markdown("---")

    all_cities = sorted(df["City"].unique())
    sel_cities = st.multiselect("📍 City", options=all_cities, default=all_cities)

    all_exp = ["Junior", "Mid-Level", "Senior"]
    sel_exp = st.multiselect("🎯 Experience Level", options=all_exp, default=all_exp)

    all_remote = sorted(df["Remote"].unique())
    sel_remote = st.multiselect("🏠 Work Type", options=all_remote, default=all_remote)

    sal_min, sal_max = int(df["Salary"].min()), int(df["Salary"].max())
    sel_salary = st.slider(
        "💰 Salary Range (CAD)",
        min_value=sal_min,
        max_value=sal_max,
        value=(sal_min, sal_max),
        step=5_000,
        format="$%d",
    )

    all_companies = sorted(df["Company"].unique())
    sel_companies = st.multiselect("🏢 Company", options=all_companies, default=all_companies)

    st.markdown("---")
    st.caption("Dataset: 350 synthetic Canadian IT postings, June 2026")

# ─── Apply filters ────────────────────────────────────────────────────────────
fdf = df[
    df["City"].isin(sel_cities)
    & df["Experience_Level"].isin(sel_exp)
    & df["Remote"].isin(sel_remote)
    & df["Salary"].between(sel_salary[0], sel_salary[1])
    & df["Company"].isin(sel_companies)
].copy()

# ─── Header ───────────────────────────────────────────────────────────────────
st.markdown(
    '<p class="dashboard-title">🇨🇦 Canadian IT Job Market Dashboard</p>',
    unsafe_allow_html=True,
)
st.markdown(
    '<p class="dashboard-subtitle">'
    "Software Developer · Python Developer · Data Analyst opportunities across Canada"
    "</p>",
    unsafe_allow_html=True,
)

# ─── KPI cards ───────────────────────────────────────────────────────────────
total     = len(fdf)
avg_sal   = fdf["Salary"].mean() if total else 0
remote_n  = int((fdf["Remote"] == "Yes").sum())
companies = fdf["Company"].nunique()

k1, k2, k3, k4 = st.columns(4)
k1.metric("📋 Total Job Postings",  f"{total:,}",              "Matching filters")
k2.metric("💰 Average Salary (CAD)", f"${avg_sal:,.0f}",        "Annual")
k3.metric("🏠 Fully Remote Jobs",   f"{remote_n:,}",
          f"{remote_n/total*100:.1f}% of results" if total else "—")
k4.metric("🏢 Companies Hiring",    f"{companies:,}",           "Unique companies")

st.markdown("---")

# ─── Helper: common chart layout ─────────────────────────────────────────────
TRANSPARENT = dict(
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    font_color="#ddd",
)

def _apply_layout(fig, **extra):
    fig.update_layout(**TRANSPARENT, **extra)
    return fig

# ─── Tabs ─────────────────────────────────────────────────────────────────────
tab_salary, tab_skills, tab_remote, tab_company, tab_table, tab_rec = st.tabs([
    "💰 Salary Analysis",
    "🔧 Skills Analysis",
    "🏠 Remote Work",
    "🏢 Companies",
    "📋 Job Listings",
    "🎯 Job Recommender",
])

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 1 — Salary Analysis
# ═══════════════════════════════════════════════════════════════════════════════
with tab_salary:
    if total == 0:
        st.warning("No data matches your current filters.")
    else:
        st.markdown('<p class="section-title">💰 Salary Analysis</p>', unsafe_allow_html=True)

        c1, c2 = st.columns(2)

        # Average salary by city
        city_sal = (
            fdf.groupby("City")["Salary"]
            .mean()
            .reset_index()
            .sort_values("Salary")
        )
        city_sal.columns = ["City", "Avg Salary"]

        fig_city = px.bar(
            city_sal, x="Avg Salary", y="City", orientation="h",
            title="Average Salary by City",
            color="Avg Salary", color_continuous_scale="Blues",
            text=city_sal["Avg Salary"].map("${:,.0f}".format),
        )
        fig_city.update_traces(textposition="outside")
        _apply_layout(fig_city, showlegend=False, coloraxis_showscale=False)
        c1.plotly_chart(fig_city, use_container_width=True)

        # Average salary by experience level
        exp_order = ["Junior", "Mid-Level", "Senior"]
        exp_sal = (
            fdf.groupby("Experience_Level")["Salary"]
            .mean()
            .reindex(exp_order)
            .reset_index()
        )
        exp_sal.columns = ["Experience Level", "Avg Salary"]
        colour_map = {"Junior": "#48bb78", "Mid-Level": "#4299e1", "Senior": "#ed8936"}

        fig_exp = px.bar(
            exp_sal, x="Experience Level", y="Avg Salary",
            title="Average Salary by Experience Level",
            color="Experience Level", color_discrete_map=colour_map,
            text=exp_sal["Avg Salary"].map("${:,.0f}".format),
        )
        fig_exp.update_traces(textposition="outside")
        _apply_layout(fig_exp, showlegend=False)
        c2.plotly_chart(fig_exp, use_container_width=True)

        # Salary distribution box plot
        fig_box = px.box(
            fdf, x="Experience_Level", y="Salary",
            title="Salary Distribution by Experience Level",
            color="Experience_Level", color_discrete_map=colour_map,
            category_orders={"Experience_Level": exp_order},
            labels={"Experience_Level": "Experience Level"},
        )
        _apply_layout(fig_box, showlegend=False)
        st.plotly_chart(fig_box, use_container_width=True)

        # Top-paying cities summary table
        st.markdown('<p class="section-title">🏆 Top 5 Highest-Paying Cities</p>', unsafe_allow_html=True)
        top_cities = (
            fdf.groupby("City")["Salary"]
            .agg(["mean", "median", "max", "count"])
            .reset_index()
            .sort_values("mean", ascending=False)
            .head(5)
        )
        top_cities.columns = ["City", "Avg Salary", "Median Salary", "Max Salary", "Job Count"]
        for col in ["Avg Salary", "Median Salary", "Max Salary"]:
            top_cities[col] = top_cities[col].map("${:,.0f}".format)
        st.dataframe(top_cities, use_container_width=True, hide_index=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 2 — Skills Analysis
# ═══════════════════════════════════════════════════════════════════════════════
with tab_skills:
    if total == 0:
        st.warning("No data matches your current filters.")
    else:
        st.markdown('<p class="section-title">🔧 Skills Analysis</p>', unsafe_allow_html=True)

        # Flatten all skills from the filtered dataset
        all_skills_flat = [
            skill.strip()
            for skills in fdf["Skills_List"]
            if isinstance(skills, list)
            for skill in skills
            if skill.strip()
        ]
        skill_counts = Counter(all_skills_flat)
        skills_df = pd.DataFrame(skill_counts.most_common(20), columns=["Skill", "Count"])

        c1, c2 = st.columns(2)

        # Top 10 horizontal bar
        top10 = skills_df.head(10).sort_values("Count")
        fig_top = px.bar(
            top10, x="Count", y="Skill", orientation="h",
            title="Top 10 Most Requested Skills",
            color="Count", color_continuous_scale="Viridis",
            text="Count",
        )
        fig_top.update_traces(textposition="outside")
        _apply_layout(fig_top, coloraxis_showscale=False)
        c1.plotly_chart(fig_top, use_container_width=True)

        # Treemap — skills frequency
        fig_tree = px.treemap(
            skills_df.head(15),
            path=["Skill"], values="Count",
            title="Skills Frequency Treemap (Top 15)",
            color="Count", color_continuous_scale="Blues",
        )
        _apply_layout(fig_tree)
        c2.plotly_chart(fig_tree, use_container_width=True)

        # Heatmap: top-10 skills × experience level
        st.markdown('<p class="section-title">Most In-Demand Technologies by Experience Level</p>',
                    unsafe_allow_html=True)

        top10_names = [r[0] for r in skill_counts.most_common(10)]
        rows = []
        for _, row in fdf.iterrows():
            if isinstance(row["Skills_List"], list):
                for sk in row["Skills_List"]:
                    sk = sk.strip()
                    if sk in top10_names:
                        rows.append({"Skill": sk, "Experience": row["Experience_Level"]})

        if rows:
            heat_df = pd.DataFrame(rows)
            pivot = (
                heat_df.groupby(["Skill", "Experience"])
                .size()
                .unstack(fill_value=0)
                .reindex(columns=["Junior", "Mid-Level", "Senior"], fill_value=0)
            )
            fig_heat = px.imshow(
                pivot,
                title="Top-10 Skills Demand by Experience Level",
                color_continuous_scale="Blues",
                aspect="auto",
                text_auto=True,
            )
            _apply_layout(fig_heat)
            st.plotly_chart(fig_heat, use_container_width=True)

        # Bubble chart — skill frequency by remote type
        st.markdown('<p class="section-title">Skill Demand by Work Type</p>', unsafe_allow_html=True)
        rows2 = []
        for _, row in fdf.iterrows():
            if isinstance(row["Skills_List"], list):
                for sk in row["Skills_List"]:
                    sk = sk.strip()
                    if sk in top10_names:
                        rows2.append({"Skill": sk, "Remote": row["Remote"]})
        if rows2:
            bubble_df = pd.DataFrame(rows2).groupby(["Skill", "Remote"]).size().reset_index(name="Count")
            fig_bubble = px.scatter(
                bubble_df, x="Skill", y="Remote", size="Count", color="Skill",
                title="Top Skill Demand by Work Type (bubble size = count)",
                size_max=40,
            )
            _apply_layout(fig_bubble, showlegend=False, xaxis_tickangle=-30)
            st.plotly_chart(fig_bubble, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 3 — Remote Work Analysis
# ═══════════════════════════════════════════════════════════════════════════════
with tab_remote:
    if total == 0:
        st.warning("No data matches your current filters.")
    else:
        st.markdown('<p class="section-title">🏠 Remote Work Analysis</p>', unsafe_allow_html=True)

        remote_colour = {"Yes": "#48bb78", "No": "#fc8181", "Hybrid": "#4299e1"}

        c1, c2 = st.columns(2)

        # Donut — remote split
        remote_counts = fdf["Remote"].value_counts().reset_index()
        remote_counts.columns = ["Work Type", "Count"]
        fig_donut = px.pie(
            remote_counts, values="Count", names="Work Type",
            title="Remote vs On-site vs Hybrid",
            color="Work Type", color_discrete_map=remote_colour,
            hole=0.45,
        )
        fig_donut.update_traces(textposition="inside", textinfo="percent+label")
        _apply_layout(fig_donut)
        c1.plotly_chart(fig_donut, use_container_width=True)

        # KPIs beneath donut
        r_pct  = (fdf["Remote"] == "Yes").mean()    * 100
        h_pct  = (fdf["Remote"] == "Hybrid").mean() * 100
        os_pct = 100 - r_pct - h_pct
        c1.info(
            f"**{r_pct:.1f}%** fully remote  |  "
            f"**{h_pct:.1f}%** hybrid  |  "
            f"**{os_pct:.1f}%** on-site"
        )

        # Stacked bar — work type by city
        city_remote = (
            fdf.groupby(["City", "Remote"])
            .size()
            .reset_index(name="Count")
        )
        fig_city_r = px.bar(
            city_remote, x="City", y="Count", color="Remote",
            title="Work Type Distribution by City",
            barmode="stack", color_discrete_map=remote_colour,
        )
        _apply_layout(fig_city_r, xaxis_tickangle=-30)
        c2.plotly_chart(fig_city_r, use_container_width=True)

        # Average salary by work type
        rem_sal = (
            fdf.groupby("Remote")["Salary"]
            .mean()
            .reset_index()
        )
        rem_sal.columns = ["Work Type", "Avg Salary"]
        fig_rem_sal = px.bar(
            rem_sal, x="Work Type", y="Avg Salary",
            title="Average Salary by Work Type",
            color="Work Type", color_discrete_map=remote_colour,
            text=rem_sal["Avg Salary"].map("${:,.0f}".format),
        )
        fig_rem_sal.update_traces(textposition="outside")
        _apply_layout(fig_rem_sal, showlegend=False)
        st.plotly_chart(fig_rem_sal, use_container_width=True)

        # Remote trend over time
        st.markdown('<p class="section-title">Remote Job Postings Over Time</p>', unsafe_allow_html=True)
        time_df = fdf.copy()
        time_df["Week"] = time_df["Posting_Date"].dt.to_period("W").dt.start_time
        trend = (
            time_df.groupby(["Week", "Remote"])
            .size()
            .reset_index(name="Count")
        )
        fig_trend = px.line(
            trend, x="Week", y="Count", color="Remote",
            title="Weekly Remote Job Posting Trend",
            color_discrete_map=remote_colour, markers=True,
        )
        _apply_layout(fig_trend)
        st.plotly_chart(fig_trend, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 4 — Company Analysis
# ═══════════════════════════════════════════════════════════════════════════════
with tab_company:
    if total == 0:
        st.warning("No data matches your current filters.")
    else:
        st.markdown('<p class="section-title">🏢 Company Analysis</p>', unsafe_allow_html=True)

        c1, c2 = st.columns(2)

        # Top companies by job count
        top_co = (
            fdf["Company"].value_counts()
            .reset_index()
            .head(15)
        )
        top_co.columns = ["Company", "Job Count"]
        top_co = top_co.sort_values("Job Count")

        fig_co = px.bar(
            top_co, x="Job Count", y="Company", orientation="h",
            title="Top 15 Companies by Job Openings",
            color="Job Count", color_continuous_scale="Blues", text="Job Count",
        )
        fig_co.update_traces(textposition="outside")
        _apply_layout(fig_co, showlegend=False, coloraxis_showscale=False)
        c1.plotly_chart(fig_co, use_container_width=True)

        # Top companies by avg salary
        co_sal = (
            fdf.groupby("Company")["Salary"]
            .mean()
            .reset_index()
            .sort_values("Salary", ascending=False)
            .head(10)
        )
        co_sal.columns = ["Company", "Avg Salary"]
        co_sal_sorted = co_sal.sort_values("Avg Salary")

        fig_co_sal = px.bar(
            co_sal_sorted, x="Avg Salary", y="Company", orientation="h",
            title="Top 10 Companies by Average Salary",
            color="Avg Salary", color_continuous_scale="Greens",
            text=co_sal_sorted["Avg Salary"].map("${:,.0f}".format),
        )
        fig_co_sal.update_traces(textposition="outside")
        _apply_layout(fig_co_sal, showlegend=False, coloraxis_showscale=False)
        c2.plotly_chart(fig_co_sal, use_container_width=True)

        # Scatter — job count vs avg salary per company
        co_stats = (
            fdf.groupby("Company")
            .agg(Job_Count=("Salary", "count"), Avg_Salary=("Salary", "mean"))
            .reset_index()
        )
        fig_scatter = px.scatter(
            co_stats, x="Job_Count", y="Avg_Salary",
            text="Company", size="Job_Count", color="Avg_Salary",
            title="Companies: Number of Postings vs Average Salary",
            labels={"Job_Count": "Job Postings", "Avg_Salary": "Avg Salary (CAD)"},
            color_continuous_scale="Viridis",
        )
        fig_scatter.update_traces(textposition="top center", textfont_size=9)
        _apply_layout(fig_scatter)
        st.plotly_chart(fig_scatter, use_container_width=True)

        # Company breakdown by experience level
        st.markdown('<p class="section-title">Experience Level Mix by Top Company</p>',
                    unsafe_allow_html=True)
        top10_cos = top_co.tail(10)["Company"].tolist()
        exp_mix = (
            fdf[fdf["Company"].isin(top10_cos)]
            .groupby(["Company", "Experience_Level"])
            .size()
            .reset_index(name="Count")
        )
        fig_exp_mix = px.bar(
            exp_mix, x="Company", y="Count", color="Experience_Level",
            title="Experience Level Distribution — Top 10 Hiring Companies",
            barmode="stack",
            color_discrete_map={"Junior": "#48bb78", "Mid-Level": "#4299e1", "Senior": "#ed8936"},
            category_orders={"Experience_Level": ["Junior", "Mid-Level", "Senior"]},
        )
        _apply_layout(fig_exp_mix, xaxis_tickangle=-30)
        st.plotly_chart(fig_exp_mix, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 5 — Job Listings
# ═══════════════════════════════════════════════════════════════════════════════
with tab_table:
    st.markdown('<p class="section-title">📋 Job Listings</p>', unsafe_allow_html=True)

    search = st.text_input("🔍 Search by title, company, city, or skill", placeholder="e.g. Python, Toronto, Shopify …")

    display = fdf.copy()
    if search.strip():
        q = search.strip()
        mask = (
            display["Job_Title"].str.contains(q, case=False, na=False)
            | display["Company"].str.contains(q, case=False, na=False)
            | display["City"].str.contains(q, case=False, na=False)
            | display["Skills"].str.contains(q, case=False, na=False)
        )
        display = display[mask]

    st.caption(f"Showing **{len(display)}** jobs")

    show_cols = ["Job_Title", "Company", "City", "Province",
                 "Salary", "Remote", "Experience_Level", "Skills", "Posting_Date"]
    out = display[show_cols].copy()
    out["Salary"]       = out["Salary"].map("${:,}".format)
    out["Posting_Date"] = out["Posting_Date"].dt.strftime("%b %d, %Y")
    out.columns = ["Job Title", "Company", "City", "Prov.",
                   "Salary (CAD)", "Remote", "Experience", "Required Skills", "Posted"]

    st.dataframe(out, use_container_width=True, hide_index=True, height=520)

    # Download
    csv_bytes = display[show_cols].to_csv(index=False).encode()
    st.download_button(
        "📥 Download Filtered Results (CSV)",
        data=csv_bytes,
        file_name="filtered_canadian_it_jobs.csv",
        mime="text/csv",
    )

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 6 — Job Recommender
# ═══════════════════════════════════════════════════════════════════════════════
with tab_rec:
    st.markdown('<p class="section-title">🎯 Job Recommender</p>', unsafe_allow_html=True)
    st.markdown("Select the skills you have and we will find your best-matching openings.")

    SELECTABLE_SKILLS = [
        "Python", "Java", "JavaScript", "TypeScript", "SQL", "React",
        "AWS", "Azure", "GCP", "Docker", "Kubernetes", "Node.js",
        "Machine Learning", "TensorFlow", "PyTorch", "Spark",
        "Git", "Linux", "Agile", "Pandas", "NumPy", "REST API",
        "C#", "Go", "Terraform", "CI/CD", "Tableau", "Power BI",
    ]

    c1, c2 = st.columns([1, 2])

    with c1:
        user_skills = st.multiselect(
            "Your Skills", options=SELECTABLE_SKILLS, default=["Python", "SQL"],
        )
        target_exp = st.selectbox(
            "Target Experience Level", ["All", "Junior", "Mid-Level", "Senior"]
        )
        work_pref = st.selectbox(
            "Work Preference", ["All", "Yes (Remote)", "Hybrid", "No (On-site)"]
        )
        min_match = st.slider("Minimum skill matches required", 1, max(1, len(user_skills) if user_skills else 1), 1)

    # Compute match scores
    def score(skills_list, wanted):
        if not isinstance(skills_list, list) or not wanted:
            return 0
        job_sk = {s.strip() for s in skills_list}
        return sum(1 for w in wanted if w in job_sk)

    rec = fdf.copy()
    if user_skills:
        rec["Match Score"] = rec["Skills_List"].apply(lambda sl: score(sl, user_skills))
        rec = rec[rec["Match Score"] >= min_match]

        if target_exp != "All":
            rec = rec[rec["Experience_Level"] == target_exp]

        remote_map = {
            "Yes (Remote)": "Yes", "Hybrid": "Hybrid", "No (On-site)": "No", "All": None
        }
        if remote_map[work_pref]:
            rec = rec[rec["Remote"] == remote_map[work_pref]]

        rec = rec.sort_values(["Match Score", "Salary"], ascending=[False, False])

        with c2:
            if len(rec):
                st.success(f"Found **{len(rec)}** matching jobs!")

                # Match score histogram
                fig_match = px.histogram(
                    rec, x="Match Score",
                    title="Distribution of Match Scores",
                    nbins=max(user_skills.__len__(), 3),
                    color_discrete_sequence=["#4299e1"],
                )
                _apply_layout(fig_match)
                st.plotly_chart(fig_match, use_container_width=True)

                # Top companies in matches
                fig_co_match = px.bar(
                    rec["Company"].value_counts().reset_index().head(8),
                    x="count", y="Company", orientation="h",
                    title="Top Companies in Your Matches",
                    color_discrete_sequence=["#48bb78"],
                    text="count",
                )
                fig_co_match.update_traces(textposition="outside")
                _apply_layout(fig_co_match, coloraxis_showscale=False)
                st.plotly_chart(fig_co_match, use_container_width=True)
            else:
                st.warning("No jobs matched. Try lowering the minimum match count or adjusting filters.")

        # Detailed job cards
        if len(rec):
            st.markdown('<p class="section-title">Top Matching Jobs</p>', unsafe_allow_html=True)
            for _, job in rec.head(10).iterrows():
                score_val = int(job["Match Score"])
                stars = "⭐" * score_val
                with st.expander(
                    f"{stars} {job['Job_Title']} @ {job['Company']}  |  "
                    f"${job['Salary']:,}/yr  |  Match: {score_val}/{len(user_skills)} skills"
                ):
                    col_a, col_b, col_c = st.columns(3)
                    col_a.markdown(f"**Location** {job['City']}, {job['Province']}")
                    col_a.markdown(f"**Remote** {job['Remote']}")
                    col_b.markdown(f"**Experience** {job['Experience_Level']}")
                    col_b.markdown(f"**Salary** ${job['Salary']:,}")
                    col_c.markdown(f"**Posted** {job['Posting_Date'].strftime('%b %d, %Y')}")
                    col_c.markdown(f"**Company** {job['Company']}")
                    st.markdown(f"**Required Skills:** `{job['Skills']}`")
    else:
        with c2:
            st.info("Select at least one skill on the left to get recommendations.")

# ─── Footer ───────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<div style='text-align:center; color:#666; font-size:0.85rem;'>"
    "🇨🇦 Canadian IT Job Market Dashboard &nbsp;|&nbsp; "
    "Built with Python, Streamlit & Plotly &nbsp;|&nbsp; "
    "Portfolio project — Computer Programming &amp; Analysis Graduate &nbsp;|&nbsp; "
    "Data is synthetic and for demonstration purposes only."
    "</div>",
    unsafe_allow_html=True,
)
