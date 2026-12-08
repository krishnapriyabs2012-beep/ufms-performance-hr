import os
import json
import pandas as pd
import plotly.express as px
import streamlit as st

try:
    from google import genai
except ImportError:
    genai = None

st.set_page_config(
    page_title="UFMS HR Performance & Talent Portal",
    page_icon="📊",
    layout="wide",
)

# ---------------------------------------------------------
# 1. INITIALIZE SESSION STATE (SYNTHETIC DATABASE)
# ---------------------------------------------------------
if "employees" not in st.session_state:
    st.session_state.employees = pd.DataFrame([
        {
            "emp_id": "EMP-101",
            "name": "Aarav Nair",
            "designation": "Talent Acquisition Specialist",
            "department": "Human Resources",
            "manager": "Meera Krishnan",
            "review_status": "Completed",
            "responsibilities": "End-to-end technical hiring, campus recruitment drives, candidate pipeline management, reducing time-to-hire.",
            "past_scores": [3.8, 4.1, 4.4],
        },
        {
            "emp_id": "EMP-102",
            "name": "Diya Menon",
            "designation": "Brand & Growth Executive",
            "department": "Marketing",
            "manager": "Rohan Deshmukh",
            "review_status": "Submitted",
            "responsibilities": "Digital campaign execution, lead generation, social media engagement, conversion rate optimization.",
            "past_scores": [3.5, 3.7, 4.0],
        },
        {
            "emp_id": "EMP-103",
            "name": "Karthik Subramanian",
            "designation": "Operations Analyst",
            "department": "Operations",
            "manager": "Ananya Iyer",
            "review_status": "Pending",
            "responsibilities": "Supply chain SLA tracking, vendor turnaround time optimization, process bottleneck reduction.",
            "past_scores": [3.9, 3.8, 3.6],
        },
        {
            "emp_id": "EMP-104",
            "name": "Sneha Reddy",
            "designation": "Enterprise Account Manager",
            "department": "Sales",
            "manager": "Vikramaditya Rao",
            "review_status": "Completed",
            "responsibilities": "B2B client retention, quarterly revenue expansion, renewal negotiations, upselling SaaS modules.",
            "past_scores": [4.0, 4.3, 4.6],
        },
        {
            "emp_id": "EMP-105",
            "name": "Rahul Verma",
            "designation": "People Analytics Associate",
            "department": "Human Resources",
            "manager": "Meera Krishnan",
            "review_status": "Pending",
            "responsibilities": "Attrition modeling, employee engagement survey analysis, HRIS dashboard reporting.",
            "past_scores": [3.4, 3.6, 3.9],
        },
    ])

if "kpis" not in st.session_state:
    st.session_state.kpis = pd.DataFrame([
        {"emp_id": "EMP-101", "kpi_name": "Monthly Qualified Hires", "target": 12.0, "actual": 11.0, "unit": "Hires"},
        {"emp_id": "EMP-101", "kpi_name": "Offer Acceptance Rate", "target": 85.0, "actual": 88.0, "unit": "%"},
        {"emp_id": "EMP-102", "kpi_name": "Marketing Qualified Leads (MQLs)", "target": 250.0, "actual": 215.0, "unit": "Leads"},
        {"emp_id": "EMP-102", "kpi_name": "Campaign ROAS", "target": 4.0, "actual": 3.6, "unit": "x"},
        {"emp_id": "EMP-103", "kpi_name": "On-Time SLA Compliance", "target": 98.0, "actual": 89.0, "unit": "%"},
        {"emp_id": "EMP-104", "kpi_name": "Quarterly Renewal Revenue", "target": 150000.0, "actual": 162000.0, "unit": "USD"},
        {"emp_id": "EMP-105", "kpi_name": "HR Monthly Reports Delivered", "target": 10.0, "actual": 8.0, "unit": "Reports"},
    ])


# ---------------------------------------------------------
# 2. GEMINI AI HELPER (WITH AUTOMATIC FALLBACKS)
# ---------------------------------------------------------
def call_gemini(prompt: str, fallback_text: str) -> str:
    api_key = st.secrets.get("GEMINI_API_KEY", "") or os.getenv("GEMINI_API_KEY", "")
    if not api_key or genai is None:
        return fallback_text
    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
        return response.text or fallback_text
    except Exception:
        return fallback_text


def compute_kpi_df() -> pd.DataFrame:
    df = st.session_state.kpis.copy()
    df["achievement_%"] = ((df["actual"] / df["target"]) * 100).round(1)
    df["status"] = df["achievement_%"].apply(
        lambda x: "Exceeded (≥100%)" if x >= 100 else ("On Track (85–99%)" if x >= 85 else "Needs Attention (<85%)")
    )
    return df.merge(st.session_state.employees[["emp_id", "name", "department", "designation", "manager"]], on="emp_id", how="left")


# ---------------------------------------------------------
# 3. SIDEBAR NAVIGATION
# ---------------------------------------------------------
st.sidebar.title("🏢 UFMS Performance Portal")
page = st.sidebar.radio(
    "Navigate Modules",
    [
        "📊 HR/Admin Dashboard & Tracker",
        "👥 Employee Management & DB",
        "🎯 Automatic KPI Calculator",
        "📈 Performance History",
        "🤖 AI Performance Suite",
    ],
)

kpi_enriched = compute_kpi_df()

# ---------------------------------------------------------
# MODULE A: HR/ADMIN DASHBOARD & REVIEW STATUS TRACKER
# ---------------------------------------------------------
if page == "📊 HR/Admin Dashboard & Tracker":
    st.title("📊 HR / Admin Performance Dashboard")
    st.caption("Real-time overview of KPI achievement, appraisal cycle progress, and departmental distribution.")

    emp_df = st.session_state.employees
    avg_kpi = kpi_enriched["achievement_%"].mean()
    completed_cnt = (emp_df["review_status"] == "Completed").sum()
    submitted_cnt = (emp_df["review_status"] == "Submitted").sum()
    pending_cnt = (emp_df["review_status"] == "Pending").sum()

    # Top Metric Cards
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Employees", len(emp_df))
    c2.metric("Avg KPI Achievement", f"{avg_kpi:.1f}%")
    c3.metric("Completed Reviews", f"{completed_cnt} / {len(emp_df)}")
    c4.metric("Pending / Submitted", f"{pending_cnt} Pending | {submitted_cnt} Submitted")

    st.divider()

    # Visualizations Row 1: Bar Chart & Pie Chart
    col_left, col_right = st.columns(2)

    with col_left:
        st.subheader("KPI Achievement by Employee (%)")
        emp_avg_kpi = (
            kpi_enriched.groupby(["name", "department"], as_index=False)["achievement_%"]
            .mean()
            .round(1)
        )
        fig_bar = px.bar(
            emp_avg_kpi,
            x="name",
            y="achievement_%",
            color="department",
            text="achievement_%",
            labels={"name": "Employee", "achievement_%": "Avg Achievement (%)"},
            color_discrete_sequence=px.colors.qualitative.Set2,
        )
        fig_bar.add_hline(y=100, line_dash="dash", line_color="green", annotation_text="100% Target")
        fig_bar.update_traces(textposition="outside")
        st.plotly_chart(fig_bar, use_container_width=True)

    with col_right:
        st.subheader("KPI Achievement Tier Breakdown")
        tier_counts = kpi_enriched["status"].value_counts().reset_index()
        tier_counts.columns = ["Tier", "Count"]
        fig_pie = px.pie(
            tier_counts,
            names="Tier",
            values="Count",
            hole=0.4,
            color="Tier",
            color_discrete_map={
                "Exceeded (≥100%)": "#2ecc71",
                "On Track (85–99%)": "#3498db",
                "Needs Attention (<85%)": "#e74c3c",
            },
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    # Visualizations Row 2: Review Status Tracker & Department Split
    col_b1, col_b2 = st.columns([1, 1.4])

    with col_b1:
        st.subheader("Appraisal Review Status Distribution")
        status_counts = emp_df["review_status"].value_counts().reset_index()
        status_counts.columns = ["Status", "Employees"]
        fig_status = px.pie(
            status_counts,
            names="Status",
            values="Employees",
            color="Status",
            color_discrete_map={
                "Completed": "#27ae60",
                "Submitted": "#f39c12",
                "Pending": "#95a5a6",
            },
        )
        st.plotly_chart(fig_status, use_container_width=True)

    with col_b2:
        st.subheader("Review Status Tracker (Update Live)")
        edited_status = st.data_editor(
            emp_df[["emp_id", "name", "department", "manager", "review_status"]],
            column_config={
                "review_status": st.column_config.SelectboxColumn(
                    "Review Status",
                    options=["Pending", "Submitted", "Completed"],
                    required=True,
                )
            },
            disabled=["emp_id", "name", "department", "manager"],
            hide_index=True,
            use_container_width=True,
        )
        if st.button("Save Review Status Updates"):
            st.session_state.employees["review_status"] = edited_status["review_status"]
            st.success("Review statuses updated!")
            st.rerun()

# ---------------------------------------------------------
# MODULE B: EMPLOYEE MANAGEMENT & SYNTHETIC DATABASE
# ---------------------------------------------------------
elif page == "👥 Employee Management & DB":
    st.title("👥 Employee Management & Database")
    st.caption("View, add, and edit employee profiles, IDs, designations, departments, and reporting managers.")

    tab_view, tab_add, tab_edit = st.tabs(["📋 Employee Directory", "➕ Add Employee", "✏️ Edit Profile"])

    with tab_view:
        dept_filter = st.multiselect(
            "Filter by Department",
            options=st.session_state.employees["department"].unique(),
            default=st.session_state.employees["department"].unique(),
        )
        filtered = st.session_state.employees[st.session_state.employees["department"].isin(dept_filter)]
        st.dataframe(
            filtered[["emp_id", "name", "designation", "department", "manager", "review_status", "responsibilities"]],
            use_container_width=True,
            hide_index=True,
        )

    with tab_add:
        with st.form("add_emp_form"):
            col1, col2 = st.columns(2)
            new_id = col1.text_input("Employee ID", value=f"EMP-{101 + len(st.session_state.employees)}")
            new_name = col2.text_input("Full Name", placeholder="e.g., Arjun Nair")
            new_desig = col1.text_input("Designation", placeholder="e.g., HR Business Partner")
            new_dept = col2.selectbox("Department", ["Human Resources", "Marketing", "Sales", "Operations", "Engineering", "Finance"])
            new_mgr = col1.text_input("Reporting Manager", placeholder="e.g., Meera Krishnan")
            new_status = col2.selectbox("Initial Review Status", ["Pending", "Submitted", "Completed"])
            new_resp = st.text_area("Key Job Responsibilities", placeholder="Describe core deliverables...")
            submitted = st.form_submit_button("Add Employee Record")

            if submitted:
                if not new_name.strip():
                    st.error("Please enter an employee name.")
                else:
                    new_row = pd.DataFrame([{
                        "emp_id": new_id.strip(),
                        "name": new_name.strip(),
                        "designation": new_desig.strip() or "Associate",
                        "department": new_dept,
                        "manager": new_mgr.strip() or "Unassigned",
                        "review_status": new_status,
                        "responsibilities": new_resp.strip() or "Standard departmental responsibilities.",
                        "past_scores": [3.5, 3.7, 3.8],
                    }])
                    st.session_state.employees = pd.concat([st.session_state.employees, new_row], ignore_index=True)
                    st.success(f"Added {new_name} ({new_id}) to the database!")

    with tab_edit:
        emp_ids = st.session_state.employees["emp_id"].tolist()
        selected_edit_id = st.selectbox("Select Employee ID to Edit", emp_ids)
        idx = st.session_state.employees[st.session_state.employees["emp_id"] == selected_edit_id].index[0]
        row = st.session_state.employees.loc[idx]

        with st.form("edit_emp_form"):
            e_name = st.text_input("Full Name", value=row["name"])
            e_desig = st.text_input("Designation", value=row["designation"])
            e_dept = st.text_input("Department", value=row["department"])
            e_mgr = st.text_input("Reporting Manager", value=row["manager"])
            e_resp = st.text_area("Job Responsibilities", value=row["responsibilities"])
            if st.form_submit_button("Update Employee Profile"):
                st.session_state.employees.loc[idx, ["name", "designation", "department", "manager", "responsibilities"]] = [
                    e_name, e_desig, e_dept, e_mgr, e_resp
                ]
                st.success(f"Updated profile for {selected_edit_id}.")

# ---------------------------------------------------------
# MODULE C: AUTOMATIC KPI CALCULATION
# ---------------------------------------------------------
elif page == "🎯 Automatic KPI Calculator":
    st.title("🎯 Automatic KPI Calculation Engine")
    st.caption("Enter actual performance values against targets to compute real-time KPI achievement percentages.")

    col_form, col_table = st.columns([1, 1.6])

    with col_form:
        st.subheader("Assign / Log KPI")
        emp_map = dict(zip(st.session_state.employees["emp_id"], st.session_state.employees["name"]))
        sel_emp = st.selectbox("Select Employee", list(emp_map.keys()), format_func=lambda x: f"{x} — {emp_map[x]}")
        kpi_title = st.text_input("KPI Metric Name", placeholder="e.g., Customer CSAT Score")
        target_val = st.number_input("Target Value", min_value=0.1, value=100.0, step=1.0)
        actual_val = st.number_input("Actual Achieved Value", min_value=0.0, value=92.0, step=1.0)
        unit_label = st.text_input("Unit", value="%")

        live_pct = (actual_val / target_val) * 100
        st.info(f"**Calculated Achievement:** `{live_pct:.1f}%`")

        if st.button("Save KPI Entry"):
            if kpi_title.strip():
                new_kpi = pd.DataFrame([{
                    "emp_id": sel_emp,
                    "kpi_name": kpi_title.strip(),
                    "target": float(target_val),
                    "actual": float(actual_val),
                    "unit": unit_label.strip() or "Units",
                }])
                st.session_state.kpis = pd.concat([st.session_state.kpis, new_kpi], ignore_index=True)
                st.success("KPI added and calculated!")
                st.rerun()
            else:
                st.warning("Enter a KPI metric name.")

    with col_table:
        st.subheader("Live KPI Scorecard (Edit Actuals Directly)")
        edited_kpis = st.data_editor(
            st.session_state.kpis,
            num_rows="dynamic",
            use_container_width=True,
        )
        if st.button("Recalculate All KPIs"):
            st.session_state.kpis = edited_kpis
            st.rerun()

        st.dataframe(
            kpi_enriched[["emp_id", "name", "kpi_name", "target", "actual", "unit", "achievement_%", "status"]],
            use_container_width=True,
            hide_index=True,
        )

# ---------------------------------------------------------
# MODULE D: PERFORMANCE HISTORY & TRENDS
# ---------------------------------------------------------
elif page == "📈 Performance History":
    st.title("📈 Appraisal History & Performance Trends")
    st.caption("Compare historical appraisal cycles (out of 5.0) across employees and departments.")

    cycles = ["FY24-H1", "FY24-H2", "FY25-H1"]
    history_rows = []
    for _, r in st.session_state.employees.iterrows():
        for cycle, score in zip(cycles, r["past_scores"]):
            history_rows.append({
                "emp_id": r["emp_id"],
                "Employee": r["name"],
                "Department": r["department"],
                "Cycle": cycle,
                "Appraisal Score": score,
            })
    hist_df = pd.DataFrame(history_rows)

    fig_trend = px.line(
        hist_df,
        x="Cycle",
        y="Appraisal Score",
        color="Employee",
        markers=True,
        range_y=[1, 5.2],
        title="Multi-Cycle Appraisal Score Trajectory (Scale: 1.0 – 5.0)",
    )
    st.plotly_chart(fig_trend, use_container_width=True)

    pivot_hist = hist_df.pivot(index=["emp_id", "Employee", "Department"], columns="Cycle", values="Appraisal Score").reset_index()
    pivot_hist["3-Cycle Avg"] = pivot_hist[cycles].mean(axis=1).round(2)
    st.dataframe(pivot_hist, use_container_width=True, hide_index=True)

# ---------------------------------------------------------
# MODULE E: 4 AI-POWERED PERFORMANCE FEATURES
# ---------------------------------------------------------
elif page == "🤖 AI Performance Suite":
    st.title("🤖 AI-Powered HR Performance Suite")
    st.caption("Powered by Gemini (with built-in smart fallbacks if no API key is configured).")

    emp_df = st.session_state.employees
    selected_id = st.selectbox(
        "Select Target Employee",
        emp_df["emp_id"].tolist(),
        format_func=lambda x: f"{x} — {emp_df.loc[emp_df['emp_id'] == x, 'name'].values[0]} ({emp_df.loc[emp_df['emp_id'] == x, 'designation'].values[0]})",
    )
    emp_record = emp_df[emp_df["emp_id"] == selected_id].iloc[0]
    emp_kpis = kpi_enriched[kpi_enriched["emp_id"] == selected_id]

    ai_tab1, ai_tab2, ai_tab3, ai_tab4 = st.tabs([
        "1️⃣ AI KPI/OKR Generator",
        "2️⃣ AI Feedback Analyzer",
        "3️⃣ AI Performance Summary",
        "4️⃣ AI Learning Recommendation",
    ])

    # 1. AI KPI/OKR Generator
    with ai_tab1:
        st.subheader("AI KPI & OKR Generator")
        custom_resp = st.text_area("Role Responsibilities", value=emp_record["responsibilities"])
        if st.button("Generate Role-Specific KPIs / OKRs"):
            prompt = (
                f"Generate 3 SMART KPIs and 2 OKRs in a clean Markdown table for a {emp_record['designation']} "
                f"in {emp_record['department']} responsible for: {custom_resp}. Include target metrics and measurement frequency."
            )
            fallback = f"""
**Suggested OKR & KPIs for {emp_record['designation']} ({emp_record['department']})**

* **Objective:** Elevate operational impact and measurable execution across core {emp_record['department']} deliverables.
* **Key Result 1:** Achieve **≥ 95%** on-time milestone completion across primary role responsibilities.
* **Key Result 2:** Improve core conversion/efficiency ratio by **15% quarter-over-quarter**.

| KPI Metric | Target Benchmark | Frequency |
| :--- | :--- | :--- |
| Core Output Quality / SLA Adherence | ≥ 95% | Monthly |
| Cycle Turnaround Time Reduction | -15% vs baseline | Quarterly |
| Stakeholder Satisfaction Score (CSAT) | ≥ 4.5 / 5.0 | Bi-Annual |
"""
            st.markdown(call_gemini(prompt, fallback))

    # 2. AI Feedback Analyzer
    with ai_tab2:
        st.subheader("AI Appraisal Feedback Quality Analyzer")
        raw_feedback = st.text_area(
            "Paste Manager or Peer Review Feedback",
            value="Karthik is a hard worker and does okay in meetings, but he needs to be more proactive and communicate better with vendors.",
        )
        if st.button("Analyze Feedback Quality"):
            prompt = (
                f"Analyze this employee appraisal feedback for vagueness, missing behavioral evidence, and bias: '{raw_feedback}'. "
                "Provide: (1) Vague Phrases Flagged, (2) Missing Evidence, and (3) A rewritten SBI (Situation-Behavior-Impact) version."
            )
            fallback = """
### 🔍 AI Feedback Audit
* **Vague Phrases Flagged:** *"hard worker"*, *"does okay"*, *"more proactive"*, *"communicate better"* — these lack observable metrics or specific incidents.
* **Missing Evidence:** No specific project names, dates, vendor SLA numbers, or business impact are cited.
* **Suggested SBI (Situation-Behavior-Impact) Rewrite:**
  > *"During Q3 vendor onboarding (Situation), follow-up emails were delayed by 48+ hours on three occasions (Behavior), which pushed SLA compliance to 89% against our 98% target (Impact). Establishing a weekly tracker will prevent future delays."*
"""
            st.markdown(call_gemini(prompt, fallback))

    # 3. AI Performance Summary
    with ai_tab3:
        st.subheader("AI Executive Performance Summary")
        kpi_summary_str = emp_kpis[["kpi_name", "target", "actual", "achievement_%"]].to_dict(orient="records")
        if st.button("Generate Performance Summary"):
            prompt = (
                f"Write a structured HR appraisal summary for {emp_record['name']} ({emp_record['designation']}, {emp_record['department']}). "
                f"Past appraisal scores: {emp_record['past_scores']}. Current KPIs: {kpi_summary_str}. "
                "Include: Overall Rating Outlook, Key Strengths, Weaknesses/Gaps, and Development Requirements."
            )
            avg_score = round(sum(emp_record["past_scores"]) / len(emp_record["past_scores"]), 2)
            fallback = f"""
### 📋 Performance Synthesis: {emp_record['name']}
* **Historical Appraisal Trend:** {emp_record['past_scores']} (3-Cycle Average: **{avg_score} / 5.0**)
* **Key Strengths:** Consistent execution on primary departmental workflows and strong alignment with reporting manager ({emp_record['manager']}).
* **Areas for Improvement:** KPIs scoring below 95% require tighter milestone tracking and earlier escalation of cross-functional bottlenecks.
* **Development Requirements:** Structured coaching in data-backed root-cause analysis and stakeholder expectation management.
"""
            st.markdown(call_gemini(prompt, fallback))

    # 4. AI Learning Recommendation
    with ai_tab4:
        st.subheader("AI Personalized Learning & L&D Recommendations")
        low_kpis = emp_kpis[emp_kpis["achievement_%"] < 100]["kpi_name"].tolist()
        gap_input = st.text_input(
            "Identified Competency Gaps",
            value=", ".join(low_kpis) if low_kpis else "Strategic leadership & executive storytelling",
        )
        if st.button("Recommend Training Programmes"):
            prompt = (
                f"Recommend 3 targeted L&D training programs for {emp_record['name']} ({emp_record['designation']} in {emp_record['department']}) "
                f"to close these competency/KPI gaps: {gap_input}. Include module title, delivery format, and expected KPI impact."
            )
            fallback = f"""
### 🎓 Recommended L&D Roadmap for {emp_record['name']}
1. **Data-Driven KPI & SLA Execution Workshop** *(4-Week Cohort)* — Directly addresses gaps in **{gap_input}** using weekly variance tracking.
2. **High-Impact Stakeholder & Vendor Communication** *(Self-Paced + Roleplay Lab)* — Equips the employee with structured escalation frameworks.
3. **Applied Analytics for {emp_record['department']}** *(Capstone Project)* — Translates raw operational metrics into predictive actions.
"""
            st.markdown(call_gemini(prompt, fallback))
