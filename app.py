import json
import os
import streamlit as st
from startupforge.llm import GroqClient, DEFAULT_MODEL, ModelError
from startupforge.engine import evaluate, unit_economics
from startupforge.demo import demo_evaluation, SAMPLE_IDEA
from startupforge.export import markdown

st.set_page_config(page_title="StartupForge AI", page_icon="⚒️", layout="wide")
st.title("⚒️ StartupForge AI")
st.caption("VENTURE INTELLIGENCE LAB  /  PLAN · ANALYSE · CRITIQUE · REFINE")
st.markdown("Turn a startup concept into an actionable venture brief with four specialist AI agents and a critical review loop.")

with st.sidebar:
    st.header("Mission control")
    mode = st.radio("Execution mode", ["Demo (no API key)", "Live AI"])
    live = mode == "Live AI"
    if live:
        key = st.text_input("Groq API key", type="password", value=os.getenv("GROQ_API_KEY", ""), help="Sent only to Groq for authentication. Not included in exports.")
        model = st.text_input("Model ID", value=os.getenv("GROQ_MODEL", DEFAULT_MODEL))
        st.markdown("[Get an API key](https://console.groq.com/keys)")
        st.caption("Your idea and evidence are sent to Groq. Avoid confidential or personal data.")
    else:
        st.info("Demo uses a fixed, synthetic wearable-coach example. No API calls or AI-generated evaluation.")
    st.divider()
    st.markdown("**Agent team**\n\n🧭 Orchestrator\n\n📊 Market · 💻 Technical\n\n💰 Finance · 🔎 Competitor\n\n🛡️ Critical reviewer · 📝 Report writer")
    st.caption("One revision round maximum. No live market search in this MVP.")

with st.container(border=True):
    st.subheader("01 / Venture brief")
    if live:
        idea = st.text_area("Describe your startup idea", placeholder=SAMPLE_IDEA, max_chars=5000, height=120)
        a,b = st.columns(2)
        market = a.text_input("Target audience / geography", placeholder="e.g. Bengaluru gym beginners", max_chars=300)
        stage = b.selectbox("Startup stage", ["Idea", "Prototype", "MVP", "Early revenue"])
        evidence = st.text_area("Evidence or assumptions (optional)", placeholder="Customer interviews, prototype results, cost estimates…", max_chars=4000)
        econ = None
        if st.checkbox("Include unit economics calculator (₹)"):
            x,y,z = st.columns(3)
            price = x.number_input("Selling price / unit", min_value=0.0, value=1500.0)
            variable = y.number_input("Variable cost / unit", min_value=0.0, value=850.0)
            fixed = z.number_input("Fixed cost / month", min_value=0.0, value=10000.0)
            econ = unit_economics(price, variable, fixed)
            st.caption(f"Contribution: ₹{econ['contribution_per_unit']:,.2f} | Monthly break-even units: {econ['break_even_units_per_month'] if econ['break_even_units_per_month'] is not None else 'Not attainable at this margin'}")
    else:
        st.write(SAMPLE_IDEA)
    run = st.button("Run AI evaluation" if live else "Run sample evaluation", type="primary", use_container_width=True)

if run:
    st.session_state.pop("result", None)
    if live and (not key.strip() or len(idea.strip()) < 20):
        st.error("Enter a Groq API key and an idea of at least 20 characters.")
    else:
        with st.status("Running the agent workflow…", expanded=True) as status:
            try:
                result = evaluate(GroqClient(key, model), idea, market, stage, evidence, econ, progress=st.write) if live else demo_evaluation(progress=st.write)
                st.session_state.result = result
                status.update(label="Evaluation complete", state="complete", expanded=False)
            except (ValueError, ModelError) as exc:
                st.error(str(exc))
                status.update(label="Evaluation failed", state="error", expanded=True)

result = st.session_state.get("result")
if result and result['mode'] == ('live' if live else 'demo'):
    st.divider()
    st.subheader("02 / Venture intelligence")
    if result['mode'] == 'demo':
        st.warning("SYNTHETIC DEMO — these are prewritten sample findings, not live AI output.")
    else:
        st.info("AI-generated hypotheses, not verified market research. Scores are subjective feasibility ratings, not probabilities of success.")
    st.caption(f"Evaluated idea: {result['input']['idea']}")
    cols = st.columns(5)
    cols[0].metric("Overall / 100", result['score'])
    for col, (name, analysis) in zip(cols[1:], result['analyses'].items()):
        col.metric(name, analysis['score'])
    st.progress(result['score'] / 100)
    if result['reviews'][-1]['verdict'] == 'revise':
        st.warning("Revision budget exhausted. Reviewer objections remain unresolved.")
    r = result['report']
    overview, specialists, strategy, audit = st.tabs(["Executive brief", "Agent reports", "MVP & strategy", "Review & trace"])
    def items(values):
        for value in values:
            st.markdown(f"- {value}")
    with overview:
        st.subheader("Executive summary")
        st.write(r['executive_summary'])
        st.subheader("SWOT analysis")
        grid = [st.columns(2), st.columns(2)]
        for col, (label, values) in zip([c for row in grid for c in row], r['swot'].items()):
            with col.container(border=True):
                st.markdown(f"**{label.title()}**")
                items(values)
        st.subheader("Recommendation")
        st.write(r['recommendation'])
    with specialists:
        for name, a in result['analyses'].items():
            with st.expander(f"{name} agent · {a['score']}/100", expanded=True):
                st.caption(result['plan']['focus'][name])
                st.write(a['summary'])
                for field in ('findings','risks','assumptions','next_steps'):
                    st.markdown(f"**{field.replace('_',' ').title()}**")
                    items(a[field])
    with strategy:
        for field in ('architecture','business_model','key_risks','roadmap','validation_experiments'):
            st.subheader(field.replace('_',' ').title())
            items(r[field])
        if result['input']['unit_economics_tool_result']:
            st.subheader("Unit economics tool output")
            st.json(result['input']['unit_economics_tool_result'])
    with audit:
        st.caption("Workflow events and reviewer feedback, not hidden model reasoning.")
        for i, review in enumerate(result['reviews'], 1):
            st.markdown(f"**Review {i}: {review['verdict'].upper()}**")
            items(review['critique'])
        st.write("Revised agents: " + (', '.join(result['revised_agents']) or 'None'))
        st.code('\n'.join(result['trace']), language=None)
    st.subheader("03 / Export")
    a,b = st.columns(2)
    a.download_button("Download Markdown report", markdown(result), "startupforge-report.md", "text/markdown", use_container_width=True)
    b.download_button("Download JSON data", json.dumps(result, indent=2, ensure_ascii=False), "startupforge-report.json", "application/json", use_container_width=True)

st.divider()
st.caption("StartupForge AI · MVP v1.0 · Decision support, not investment advice.")
