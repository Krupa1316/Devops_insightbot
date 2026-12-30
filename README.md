# DevOps InsightBot: AI bottleneck analysis for sprint metrics

DevOps InsightBot is a Streamlit app that reads your team's sprint metrics and uses a large language model to explain what is slowing delivery down. Paste a sprint report, or pull numbers from GitHub and Jira, and it returns a short report with the two or three biggest bottlenecks, the evidence for each, and practical fixes.

It is aimed at engineering leads, DevOps engineers and scrum teams who want a quick second opinion on their delivery metrics.

## What it does

- **Finds bottlenecks with AI:** each finding is tied back to a number in your report, such as slow pull request reviews or a high share of flaky tests
- **Recommends next steps:** one or two actions per bottleneck
- **Reads GitHub:** average time from opening to merging, over the merged pull requests in your 20 most recent closed ones
- **Reads Jira:** story points, bugs and completed issues from the latest sprint
- **Exports the report:** download it as a text file

## Tech stack

Python, Streamlit, Groq (LLM), GitHub API through PyGithub, Jira Agile API and Slack SDK.

## Getting started

### 1. Install

```bash
git clone https://github.com/Krupa1316/Devops_insightbot.git
cd Devops_insightbot

python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS or Linux

pip install -r requirements.txt pyperclip
```

`pyperclip` is listed separately because the app needs it and `requirements.txt` does not include it yet.

### 2. Add your keys

Create a file named `.env` in the project folder. Only the Groq key is needed to analyse a pasted report.

```env
# Required
GROQ_API_KEY=your_groq_api_key

# Optional: GitHub metrics
GITHUB_TOKEN=your_github_token
GITHUB_REPO=owner/repository

# Optional: Jira metrics
JIRA_EMAIL=you@example.com
JIRA_API_TOKEN=your_jira_token
JIRA_BASE_URL=https://yourcompany.atlassian.net
JIRA_PROJECT_KEY=ABC

# Optional: Slack
SLACK_BOT_TOKEN=xoxb-your-token
SLACK_CHANNEL_ID=C0XXXXXXX
```

| Key | Where to get it |
|---|---|
| Groq | https://console.groq.com, under API Keys |
| GitHub | GitHub Settings, Developer settings, Fine-grained tokens, with read access to pull requests |
| Jira | https://id.atlassian.com/manage-profile/security/api-tokens |
| Slack | https://api.slack.com/apps, a bot with the `chat:write` scope |

Never commit your `.env` file.

### 3. Choose a current model

`main.py` asks Groq for `llama3-70b-8192`, which [Groq has since shut down](https://console.groq.com/docs/deprecations). Before you run the app, change the `model=` value in `analyze_devops_metrics` to one that Groq currently offers, such as `openai/gpt-oss-120b`.

### 4. Run

```bash
streamlit run main.py
```

Streamlit opens the app in your browser, normally at http://localhost:8501

## Example input

The app opens with a sample report, so you can try it straight away:

```text
KEY METRICS
- Deployment Frequency: 2/week
- Build Success Rate: 78%
- PR Review Time: 3.6 days
- Lead Time for Changes: 5.1 days
- MTTR (Mean Time to Recovery): 2.2 days

DETAILED METRICS
- Story Points Completed: 42
- Team Size: 6 Engineers
- Test Coverage: 71%
- Flaky Tests: 17%
- Failed Builds: 13
```

The report comes back in three parts: **Analysis Summary**, **Identified Bottlenecks** and **Actionable Recommendations**.

## Known issues

- The **Post AI Report to Slack** and **Copy Report to Clipboard** buttons do not work yet, because the page reloads and loses the report when they are pressed. Use the download button instead.
- Numbers fetched from GitHub or Jira are shown on the page but are lost on the next click. Copy them into the text box before you press **Analyze with AI**.

## Roadmap

- Fix the Slack and clipboard buttons
- Keep fetched metrics between clicks
- PDF export
- Deployment on Streamlit Cloud
- Automated linting and tests

## Contributing

Pull requests are welcome. Fork the repository, make your change on a feature branch and open a pull request.

## License

MIT License © 2025 Kolli Krupa Johnson
