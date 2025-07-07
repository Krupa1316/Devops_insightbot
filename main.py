import os
import streamlit as st
from dotenv import load_dotenv
from groq import Groq
from github import Github
from datetime import datetime, timezone
import requests
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError
import pyperclip

# Load environment variables
load_dotenv()

# API Keys
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
GITHUB_REPO = os.getenv("GITHUB_REPO")
JIRA_EMAIL = os.getenv("JIRA_EMAIL")
JIRA_API_TOKEN = os.getenv("JIRA_API_TOKEN")
JIRA_BASE_URL = os.getenv("JIRA_BASE_URL")
JIRA_PROJECT_KEY = os.getenv("JIRA_PROJECT_KEY")
SLACK_BOT_TOKEN = os.getenv("SLACK_BOT_TOKEN")
SLACK_CHANNEL_ID = os.getenv("SLACK_CHANNEL_ID")

# Initialize Groq Client
client = Groq(api_key=GROQ_API_KEY)

# GitHub PR Metrics
def fetch_github_metrics():
    try:
        g = Github(GITHUB_TOKEN)
        repo = g.get_repo(GITHUB_REPO)
        pulls = repo.get_pulls(state='closed', sort='created', direction='desc')
        total_review_time = 0
        merged_count = 0

        for pr in pulls[:20]:
            if pr.merged:
                created_at = pr.created_at.replace(tzinfo=timezone.utc)
                merged_at = pr.merged_at.replace(tzinfo=timezone.utc)
                review_time = (merged_at - created_at).total_seconds() / 86400
                total_review_time += review_time
                merged_count += 1

        avg_review_time = total_review_time / merged_count if merged_count > 0 else 0

        return {
            "repo": repo.full_name,
            "average_pr_review_time": round(avg_review_time, 2),
            "prs_analyzed": merged_count
        }
    except Exception as e:
        return {"error": str(e)}

# Jira Sprint Metrics
def fetch_jira_metrics():
    try:
        auth = (JIRA_EMAIL, JIRA_API_TOKEN)
        headers = {"Accept": "application/json"}

        boards_url = f"{JIRA_BASE_URL}/rest/agile/1.0/board"
        boards_res = requests.get(boards_url, auth=auth, headers=headers)
        boards_res.raise_for_status()
        board_id = boards_res.json()["values"][0]["id"]

        sprints_url = f"{JIRA_BASE_URL}/rest/agile/1.0/board/{board_id}/sprint"
        sprints_res = requests.get(sprints_url, auth=auth, headers=headers)
        sprints_res.raise_for_status()
        latest_sprint = sprints_res.json()["values"][-1]
        sprint_id = latest_sprint["id"]

        issues_url = f"{JIRA_BASE_URL}/rest/agile/1.0/sprint/{sprint_id}/issue"
        issues_res = requests.get(issues_url, auth=auth, headers=headers)
        issues_res.raise_for_status()
        issues = issues_res.json()["issues"]

        story_points_total = 0
        bugs = 0
        done_issues = 0

        for issue in issues:
            fields = issue["fields"]
            if fields.get("issuetype", {}).get("name") == "Bug":
                bugs += 1
            if fields.get("status", {}).get("name") == "Done":
                done_issues += 1
            if fields.get("customfield_10016"):
                story_points_total += fields["customfield_10016"]

        return {
            "sprint_name": latest_sprint["name"],
            "story_points_completed": story_points_total,
            "bugs_fixed": bugs,
            "issues_done": done_issues,
            "issues_total": len(issues)
        }
    except Exception as e:
        return {"error": str(e)}

# Slack Integration
def send_to_slack(message_text):
    try:
        client = WebClient(token=SLACK_BOT_TOKEN)
        response = client.chat_postMessage(
            channel=SLACK_CHANNEL_ID,
            text=message_text
        )
        return True, response["ts"]
    except SlackApiError as e:
        return False, f"Slack error: {e.response['error']}"
    except Exception as e:
        return False, str(e)

# LLM Prompt for Sprint Analysis
def analyze_devops_metrics(metrics_report):
    prompt = f"""
You are an elite DevOps consultant specialized in productivity analysis and pipeline optimization. Your goal is to provide a comprehensive, actionable report based on the provided "Sprint Metrics Report."

Your analysis should be critical, insightful, and directly lead to concrete recommendations. Focus only on the data provided.

Strictly follow this structure for your output:

## 1. Analysis Summary
A brief, high-level assessment of the sprint's overall health and key takeaways from the metrics.

## 2. Identified Bottlenecks
Identify 2-3 *most critical* potential bottlenecks impacting the team's software delivery pipeline. For each bottleneck:
- **Bottleneck Name:** A concise, descriptive name (e.g., "Slow PR Review Process").
- **Evidence & Impact:** Clearly explain *why* this is a bottleneck, referencing specific metrics from the report (e.g., "Average PR Review Time of 4.2 days, significantly above the 1-day target"). Describe the negative consequences on productivity, delivery speed, or quality.

## 3. Actionable Recommendations
For each identified bottleneck from section 2, provide 1-2 concrete, practical, and immediately actionable process improvements. Focus on steps the team can take without major tool changes or long-term investments. Each recommendation should directly address its corresponding bottleneck.

---
Sprint Metrics Report:
{metrics_report}
    """

    try:
        response = client.chat.completions.create(
            model="llama3-70b-8192",
            messages=[
                {"role": "system", "content": "You are a highly skilled DevOps productivity consultant."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.4,
            max_tokens=1200
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"❌ Error: {str(e)}"

# Streamlit App
st.set_page_config(page_title="DevOps InsightBot", layout="wide")

# Title Section
st.markdown("<h1 style='text-align: center;'>🚀 DevOps InsightBot</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center;'>Your AI-powered DevOps productivity analyzer and Slack assistant</p>", unsafe_allow_html=True)

# Default Metrics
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

user_input = st.text_area("📋 Paste your Sprint Metrics Report:", value=default_report, height=350)

# GitHub Button
if st.button("🔄 Fetch PR Metrics from GitHub"):
    st.subheader("📡 GitHub PR Metrics")
    with st.spinner("Fetching GitHub data..."):
        gh = fetch_github_metrics()
        if "error" in gh:
            st.error(f"❌ GitHub Error: {gh['error']}")
        else:
            st.markdown(f"""
            - **Repository**: `{gh['repo']}`
            - **Average PR Review Time**: `{gh['average_pr_review_time']} days`
            - **PRs Analyzed**: `{gh['prs_analyzed']}`
            """)
            user_input += f"\n- PR Review Time: {gh['average_pr_review_time']} days"

# Jira Button
if st.button("🔄 Fetch Sprint Metrics from Jira"):
    st.subheader("📡 Jira Sprint Metrics")
    with st.spinner("Fetching Jira data..."):
        jm = fetch_jira_metrics()
        if "error" in jm:
            st.error(f"❌ Jira Error: {jm['error']}")
        else:
            st.markdown(f"""
            - **Sprint**: `{jm['sprint_name']}`
            - **Story Points Completed**: `{jm['story_points_completed']}`
            - **Bugs Fixed**: `{jm['bugs_fixed']}`
            - **Issues Done**: `{jm['issues_done']} / {jm['issues_total']}`
            """)
            user_input += f"""
- Sprint: {jm['sprint_name']}
- Story Points Completed: {jm['story_points_completed']}
- Bugs Fixed: {jm['bugs_fixed']}
- Issues Done: {jm['issues_done']} / {jm['issues_total']}
"""

# AI Analysis
report = ""
if st.button("🧠 Analyze with AI"):
    with st.spinner("Analyzing with LLM..."):
        report = analyze_devops_metrics(user_input)
        st.subheader("📈 AI-Generated Sprint Report")
        st.code(report, language="markdown")

# Slack + Copy + Download
if report:
    st.subheader("📤 Export Options")

    if st.button("📬 Post AI Report to Slack"):
        with st.spinner("Sending to Slack..."):
            success, msg = send_to_slack(report)
            if success:
                st.success("✅ Report sent to Slack successfully!")
            else:
                st.error(f"❌ Failed to send to Slack: {msg}")

    if st.button("📋 Copy Report to Clipboard"):
        pyperclip.copy(report)
        st.success("✅ Report copied to clipboard!")

    st.download_button(
        label="⬇️ Download Report as TXT",
        data=report,
        file_name="sprint_report.txt",
        mime="text/plain"
    )

# How to Use
with st.expander("📘 How to Use This App"):
    st.markdown("""
1. 📋 Paste your sprint metrics into the text box (or fetch via GitHub/Jira).
2. 🧠 Click 'Analyze with AI' to get bottleneck analysis and recommendations.
3. 📤 Send the generated report to Slack.
4. 📋 Optionally copy or download the report for documentation.

**Tips:**
- Customize the prompt in the code to adjust tone or format.
- Use `.env` to manage secrets (never commit this to GitHub).
- Works best with detailed sprint metrics.

---
Made with ❤️ for DevOps teams and hackathons!
    """)

# Footer
st.markdown("---")
st.caption("Built with ❤️ using Streamlit, Groq, GitHub, Jira & Slack")
