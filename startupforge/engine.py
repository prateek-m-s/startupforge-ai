"""Bounded agent orchestration with a reviewer-driven revision loop."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from math import ceil, isfinite
from datetime import datetime, timezone

ROLES = {
    "Market": "Identify target customer, demand hypotheses, acquisition channels and validation experiments. Do not claim market research was performed.",
    "Technical": "Design a feasible MVP, architecture, stack, data flow, security and engineering trade-offs.",
    "Finance": "Assess revenue model, cost drivers, unit economics and funding assumptions. Use the provided calculator results if available; do not fabricate inputs.",
    "Competitor": "Identify plausible alternatives and differentiation hypotheses. Do not invent competitor data or claim current research.",
}
PLAN = {"focus": {name: "specific assignment" for name in ROLES}}
ANALYSIS = {"score": "integer 0-100 (heuristic feasibility, higher is better)", "summary": "string", "findings": ["string"], "risks": ["string"], "assumptions": ["string"], "next_steps": ["string"]}
REVIEW = {"verdict": "accept or revise", "critique": ["string"], "revise_agents": ["exact specialist names from Market, Technical, Finance, Competitor; empty if accept"]}
REPORT = {"executive_summary": "string", "swot": {k: ["string"] for k in ("strengths", "weaknesses", "opportunities", "threats")}, "architecture": ["string"], "business_model": ["string"], "key_risks": ["string"], "roadmap": ["string"], "validation_experiments": ["string"], "recommendation": "string"}


def unit_economics(price, variable_cost, fixed_cost):
    if any(not isfinite(x) or x < 0 for x in (price, variable_cost, fixed_cost)):
        raise ValueError("Costs and price must be finite and nonnegative.")
    margin = price - variable_cost
    return {"price_per_unit": price, "variable_cost_per_unit": variable_cost, "fixed_cost_per_month": fixed_cost, "contribution_per_unit": round(margin, 2), "break_even_units_per_month": ceil(fixed_cost / margin) if margin > 0 else None, "note": "Illustrative, based only on user-entered assumptions; null break-even means nonpositive contribution."}


def validate(data, shape, path="response"):
    if isinstance(shape, dict):
        if not isinstance(data, dict):
            raise ValueError(f"{path}: expected object")
        for k, v in shape.items():
            if k not in data:
                raise ValueError(f"{path}: missing {k}")
            validate(data[k], v, f"{path}.{k}")
    elif isinstance(shape, list):
        if not isinstance(data, list):
            raise ValueError(f"{path}: expected list")
        for item in data:
            validate(item, "string", path)
    elif shape.startswith("integer"):
        if type(data) is not int or not 0 <= data <= 100:
            raise ValueError(f"{path}: expected integer 0–100")
    elif not isinstance(data, str) or not data.strip():
        raise ValueError(f"{path}: expected nonempty string")
    return data


def evaluate(client, idea, market="", stage="Idea", evidence="", economics=None, progress=lambda message: None):
    idea = idea.strip()
    if not 20 <= len(idea) <= 5000:
        raise ValueError("Describe your idea in 20–5000 characters.")
    context = {"idea": idea, "target_market": market, "stage": stage, "founder_supplied_evidence_unverified": evidence, "unit_economics_tool_result": economics}
    trace = []
    def emit(message):
        trace.append(message)
        progress(message)
    def ask(role, inputs, schema):
        # One repair attempt on schema mismatch, never an unbounded loop.
        for attempt in range(2):
            data = client.complete(role, inputs, schema)
            try:
                return validate(data, schema)
            except ValueError as exc:
                if attempt:
                    raise ValueError(f"Agent schema validation failed: {exc}") from None
                inputs = {"original_context": inputs, "validation_error": str(exc), "instruction": "Correct the response to match the schema exactly."}
    emit("Orchestrator · creating specialist assignments")
    plan = ask("You are a startup research coordinator. Tailor four specialist assignments to the idea and evidence.", context, PLAN)
    def specialist(name, critique=None, prior=None):
        return ask(f"You are the {name} specialist. {ROLES[name]}", {"startup": context, "assignment": plan["focus"][name], "review_feedback": critique, "previous_analysis": prior}, ANALYSIS)
    analyses = {}
    emit("Specialists · analysing in parallel (two workers)")
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = {pool.submit(specialist, name): name for name in ROLES}
        for job in as_completed(jobs):
            name = jobs[job]
            analyses[name] = job.result()
            emit(f"{name} agent · complete")
    def review():
        result = ask("You are a skeptical reviewer. Check contradictions, missing validation, unsupported claims and risky assumptions. Request revisions only for agents needing material improvement. Use verdict accept or revise and exact agent names.", {"startup": context, "analyses": analyses}, REVIEW)
        if result["verdict"] not in ("accept", "revise"):
            raise ValueError("Reviewer returned an invalid verdict.")
        if any(n not in ROLES for n in result["revise_agents"]) or (result["verdict"] == "revise" and not result["revise_agents"]) or (result["verdict"] == "accept" and result["revise_agents"]):
            raise ValueError("Reviewer returned inconsistent routing.")
        return result
    emit("Critical reviewer · checking specialist findings")
    reviews = [review()]
    revised = []
    if reviews[-1]["verdict"] == "revise":
        for name in dict.fromkeys(reviews[-1]["revise_agents"]):
            emit(f"{name} agent · revising based on reviewer feedback")
            analyses[name] = specialist(name, reviews[-1]["critique"], analyses[name])
            revised.append(name)
        emit("Critical reviewer · rechecking revised findings")
        reviews.append(review())
    emit("Report agent · synthesizing decision brief")
    report = ask("You are a startup strategy writer. Synthesize the specialist findings into an actionable brief. Include unresolved reviewer objections and distinguish assumptions from evidence. Do not imply verified market research or investment certainty.", {"startup": context, "analyses": analyses, "reviews": reviews}, REPORT)
    emit("Workflow · complete")
    return {"mode": "live", "created_at": datetime.now(timezone.utc).isoformat(), "input": context, "plan": plan, "analyses": {n: analyses[n] for n in ROLES}, "reviews": reviews, "revised_agents": revised, "score": round(sum(a["score"] for a in analyses.values()) / len(ROLES)), "report": report, "trace": trace}
