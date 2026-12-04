# ⚒️ StartupForge AI

**An agentic venture evaluation lab.** Turn a startup idea into a structured decision brief using a coordinated team of LLM specialists, a critical reviewer, and bounded feedback-driven revision.

## Features

- Orchestrator generates tailored assignments for four specialists.
- Market, technical, finance, and competitor agents run independently with two parallel workers.
- A critical reviewer chooses which agents should revise their findings. One revision round prevents unbounded execution and API spending.
- Deterministic unit-economics calculator grounds the finance analysis in optional founder-entered assumptions.
- Final report: heuristic feasibility scores, SWOT, technical architecture, business model, risks, validation experiments, MVP roadmap, and recommendation.
- Streamlit dashboard with workflow trace and Markdown/JSON exports.
- Offline synthetic demo: explore the workflow without credentials.

## Architecture

```mermaid
flowchart TD
    A[Startup brief + optional evidence] --> B[Orchestrator]
    A --> C[Unit economics calculator]
    B --> D[Market agent]
    B --> E[Technical agent]
    B --> F[Finance agent]
    C --> F
    B --> G[Competitor agent]
    D --> H[Critical reviewer]
    E --> H
    F --> H
    G --> H
    H --> I{Revision needed and budget remains?}
    I -->|Yes| J[Selected agents revise]
    J --> H
    I -->|No| K[Report synthesis]
    K --> L[Dashboard + exports]
```

The agentic behavior comes from dynamic assignments and reviewer-driven conditional routing, not simply four static chatbot prompts. Generative AI produces assessments and the synthesized report. The calculator is ordinary deterministic Python, not an LLM calculation. Agent roles use the same configurable underlying model; this is a bounded workflow, not a general-purpose autonomous system.

## Quick start (Windows PowerShell)

Requires Python 3.10+ and, for Live AI, a Groq API key.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Linux/macOS: `python3 -m venv .venv`, then use `.venv/bin/python` instead of `.\.venv\Scripts\python.exe` in the last two commands.

Open the local URL printed by Streamlit (normally `http://localhost:8501`). Try **Demo** first. For real analysis, choose **Live AI**, get a key from [Groq](https://console.groq.com/keys), enter it in the password field, and submit your idea. The default model is `openai/gpt-oss-20b`; change the model ID if your account has different availability. API usage is subject to provider limits and pricing. See [Groq API documentation](https://console.groq.com/docs/api-reference).

Alternatively, set `$env:GROQ_API_KEY = "your-key"` and optionally `$env:GROQ_MODEL = "model-id"` before launching. `.env.example` is a reference, not auto-loaded. Never commit real credentials.

## Project layout

```text
startupforge-ai/
├── app.py                  # Streamlit interface
├── startupforge/
│   ├── llm.py              # API client, retries and error handling
│   ├── engine.py           # Planning, specialist agents, review, tools
│   ├── demo.py             # Offline synthetic example
│   └── export.py           # Markdown report generator
├── tests/test_engine.py    # Offline unit tests
├── .streamlit/config.toml  # Theme
├── .github/workflows/tests.yml
├── .env.example
├── .gitignore
└── requirements.txt
```

## Test

```sh
python -m unittest discover -s tests -v
python -m compileall -q app.py startupforge
```

## Limitations and responsible use

- This MVP has no web research integration. Competitor and market analyses are hypotheses, not verified facts. Any supplied evidence is not independently verified.
- Scores are equal-weighted subjective feasibility ratings, not success probabilities. Demo data is explicitly synthetic and fixed to one sample idea.
- Live mode transmits the idea and supplied context to Groq. Do not input confidential business details or personal data. The app does not deliberately persist credentials or report data to disk, though browser/session and provider handling still apply.
- Real API behavior depends on available models, quota, network and valid credentials. This project is for decision support, not investment advice.
- Workflow halts after one revision round, even if the reviewer has remaining objections. The UI and report flag this case.

## Next steps

Add verifiable web research and citations, evidence grading, scenario modelling, persistent history and benchmark datasets for evaluating output quality.

## Application Preview

### Interactive Dashboard
![Dashboard](assets/dashboard.png)

### Startup Evaluation
![Evaluation](assets/evaluation.png)

### Multi-Agent Analysis
![Agent Reports](assets/agents.png)

### Agent Execution Trace
![Execution Trace](assets/execution.png)



[![Live Demo](https://img.shields.io/badge/Live_Demo-Launch_App-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://startupforge-ai-lab.streamlit.app/)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Agentic AI](https://img.shields.io/badge/Agentic_AI-Multi_Agent-8A2BE2?style=for-the-badge)
![Groq](https://img.shields.io/badge/Groq-AI_Inference-F55036?style=for-the-badge)