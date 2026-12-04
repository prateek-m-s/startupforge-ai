"""Plain Markdown export; no secrets or hidden prompts included."""
def markdown(result):
    r = result['report']
    lines = ["# StartupForge AI — Evaluation", "", f"Mode: **{result['mode']}** | Created: {result['created_at']}", "", "**Unverified hypotheses; scores are heuristic, not predictions.**", "", "## Startup idea", result['input']['idea'], "", f"## Overall feasibility: {result['score']}/100", r['executive_summary'], "", "## Specialist assessments"]
    for name, a in result['analyses'].items():
        lines += ["", f"### {name} — {a['score']}/100", a['summary']]
        for field in ('findings', 'risks', 'assumptions', 'next_steps'):
            lines += [f"**{field.replace('_', ' ').title()}**"] + [f"- {x}" for x in a[field]] + [""]
    lines += ["## SWOT"]
    for name, items in r['swot'].items():
        lines += [f"### {name.title()}"] + [f"- {x}" for x in items]
    for field in ('architecture','business_model','key_risks','roadmap','validation_experiments'):
        lines += ["", f"## {field.replace('_', ' ').title()}"] + [f"- {x}" for x in r[field]]
    lines += ["", "## Critical review"]
    for review in result['reviews']:
        lines += [f"**Verdict: {review['verdict']}**"] + [f"- {x}" for x in review['critique']]
    if result['reviews'][-1]['verdict'] == 'revise':
        lines += ["**Revision budget exhausted; unresolved objections remain.**"]
    econ = result['input']['unit_economics_tool_result']
    if econ:
        lines += ["", "## Calculator (user assumptions)"] + [f"- {k.replace('_',' ')}: {v}" for k,v in econ.items()]
    lines += ["", "## Recommendation", r['recommendation'], "", "## Execution trace"] + [f"- {x}" for x in result['trace']]
    return '\n'.join(lines)
