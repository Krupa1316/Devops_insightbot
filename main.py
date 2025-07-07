import os
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

# -----------------------------------------------------
# 🔹 Load API key from .env file
# -----------------------------------------------------
load_dotenv()
api_key = os.getenv("GROQ_API_KEY")

# -----------------------------------------------------
# 🔹 Initialize Groq client
# -----------------------------------------------------
client = Groq(api_key=api_key)

# -----------------------------------------------------
# 🔹 Streamlit Page Configuration
# -----------------------------------------------------
st.set_page_config(page_title="DevOps InsightBot", layout="wide")
st.title("🚀 DevOps InsightBot")
st.markdown(
    "AI-powered productivity & bottleneck analyzer for engineering teams. "
    "Uses Groq's `llama3-70b-8192` model to generate actionable insights."
)

# -----------------------------------------------------
# 🔹 Default Sprint Report Example
# -----------------------------------------------------
default_report = """
===============================================================
SPRINT METRICS REPORT - TEAM ALPHA
===============================================================
KEY METRICS
- Deployment Frequency: 2/week
- Build Success Rate: 78%
- PR Review Time: 3.6 days
- Lead Time for Changes: 5.1 days
- MTTR (Mean Time to Recovery): 2.2 days

DETAILED METRICS
- Story Points Completed: 42
- Team Size: 6 Engineers
- Avg PRs per Engineer: 6
- Test Coverage: 71%
- Flaky Tests: 17%
- Failed Builds: 13
"""

# -----------------------------------------------------
# 🔹 Prompt Engineering & LLM Analysis Function
# -----------------------------------------------------
def analyze_devops_metrics(metrics_report):
    prompt = f"""
You are a world-class DevOps consultant.

Your job is to analyze the following Sprint Metrics Report and provide:

## 1. Analysis Summary
Give a brief, high-level summary of the team's productivity, strengths, or concerns.

## 2. Identified Bottlenecks
Identify 2-3 critical bottlenecks.
For each, include:
- **Bottleneck Name**
- **Evidence & Impact** (reference metrics, explain consequences)

## 3. Actionable Recommendations
For each bottleneck, suggest 1–2 specific actions the team can take.

Be practical, use only the data below.

----
Sprint Metrics Report:
{metrics_report}
    """

    try:
        response = client.chat.completions.create(
            model="llama3-70b-8192",
            messages=[
                {"role": "system", "content": "You are a helpful DevOps expert."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.4
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"❌ Groq Error: {e}"

# -----------------------------------------------------
# 🔹 Streamlit UI: Input Box
# -----------------------------------------------------
user_input = st.text_area(
    "📋 Paste Your Sprint Metrics Report Here:",
    value=default_report,
    height=400,
    help="Include metrics like PR review time, test coverage, build failures, MTTR, etc."
)

# -----------------------------------------------------
# 🔹 Analyze Button
# -----------------------------------------------------
if st.button("🔍 Analyze Sprint Report"):
    with st.spinner("Analyzing report using Groq LLaMA 3..."):
        result = analyze_devops_metrics(user_input)

        # -----------------------------------------------------
        # 🔹 Display AI Output
        # -----------------------------------------------------
        st.markdown("---")
        st.subheader("📊 AI-Generated Sprint Analysis")
        st.markdown(result)

        # -----------------------------------------------------
        # 🔹 Export Options
        # -----------------------------------------------------
        st.markdown("## 📤 Export Options")

        # Copy to clipboard (shown in st.code)
        st.code(result, language="markdown")

        # Download as markdown file
        st.download_button(
            label="⬇️ Download as Markdown",
            data=result,
            file_name="devops_insight_report.md",
            mime="text/markdown"
        )
