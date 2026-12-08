# UFMS HR Performance & Talent Portal

An interactive HR Performance Management, KPI Tracking, and AI Talent Suite built with Streamlit, Plotly, and Google Gemini.

## Features
1. **HR/Admin Dashboard & Review Tracker**: Interactive Plotly bar and pie charts for KPI achievement, tier distribution, and live appraisal status updates (`Pending`, `Submitted`, `Completed`).
2. **Employee Management & Database**: View, filter, add, and edit employee profiles, IDs, designations, departments, and reporting managers.
3. **Automatic KPI Calculator**: Calculate KPI achievement percentages live from target vs. actual values.
4. **Performance History**: Multi-cycle appraisal score trends (FY24-H1 to FY25-H1) and comparative summary tables.
5. **AI Performance Suite**:
   - **AI KPI/OKR Generator**
   - **AI Feedback Analyzer** (Situation-Behavior-Impact audit)
   - **AI Performance Summary**
   - **AI Learning Recommendation**

## Setup & Deployment
1. Install dependencies: `pip install -r requirements.txt`
2. Run locally: `streamlit run app.py`
3. *(Optional)* Add `GEMINI_API_KEY = "your-api-key"` in `.streamlit/secrets.toml` or Streamlit Cloud Secrets (built-in smart fallbacks work automatically without a key).
