"""Deterministic, explicitly synthetic sample; not an AI response."""
from .engine import evaluate, ROLES

SAMPLE_IDEA = "A wearable fitness coach using dual motion sensors and haptic feedback to help gym beginners improve exercise form without a camera."

class DemoClient:
    def complete(self, role, context, schema):
        if "focus" in schema:
            return {"focus": {n: f"Assess wearable fitness coach from the {n.lower()} perspective." for n in ROLES}}
        if "score" in schema:
            n = next(n for n in ROLES if f"the {n} specialist" in role)
            data = {
                "Market": (72, "Gym beginners are a plausible early audience.", ["Interview gym beginners and trainers", "Test willingness to pay with a landing page"], ["Adoption and retention are unverified"]),
                "Technical": (78, "A dual-IMU prototype is technically plausible.", ["ESP32, IMUs, vibration motors and BLE", "Calibrate per user and validate against trainer labels"], ["Sensor drift and incorrect feedback"]),
                "Finance": (58, "Hardware margin is uncertain until component costs are measured.", ["Build a bill of materials", "Model returns and warranty costs"], ["Price sensitivity and manufacturing cost"]),
                "Competitor": (66, "Camera-based form tools and human coaching are plausible alternatives.", ["Compare privacy, latency and comfort", "Verify named competitors independently"], ["Differentiation may not be durable"]),
            }
            score, summary, findings, risks = data[n]
            if context.get("review_feedback"):
                findings = findings + ["Run a ten-user paid-pilot experiment before assuming recurring revenue."]
            return {"score": score, "summary": summary, "findings": findings, "risks": risks, "assumptions": ["All sample findings are fictional hypotheses."], "next_steps": ["Collect direct evidence before committing resources."]}
        if "verdict" in schema:
            revised = len(context["analyses"]["Finance"]["findings"]) > 2
            return {"verdict": "accept" if revised else "revise", "critique": ["Sample reviewer: add a pricing validation experiment." if not revised else "Sample reviewer: pricing experiment added; evidence still needed."], "revise_agents": [] if revised else ["Finance"]}
        return {"executive_summary": "Illustrative case: a camera-free wearable coach could be tested with a narrow exercise set. No market evidence has been verified.", "swot": {"strengths": ["Camera-free feedback"], "weaknesses": ["Calibration and comfort"], "opportunities": ["Gym pilot partnerships"], "threats": ["Existing coaching alternatives"]}, "architecture": ["Dual IMUs → ESP32 → sensor fusion → deviation detection", "Haptic feedback + BLE dashboard"], "business_model": ["Test one-time hardware sale", "Treat optional subscription as a hypothesis"], "key_risks": ["Unsafe or inaccurate correction", "Unproven willingness to pay"], "roadmap": ["Week 1: sensor prototype", "Week 2: calibration and labelled data", "Week 3: supervised pilot", "Week 4: refine and test pricing"], "validation_experiments": ["Compare feedback against trainer labels", "Interview ten users and measure willingness to pay"], "recommendation": "Prototype and validate before scaling. This is a synthetic demonstration, not a real assessment."}


def demo_evaluation(progress=lambda message: None):
    result = evaluate(DemoClient(), SAMPLE_IDEA, "Gym beginners", progress=progress)
    result["mode"] = "demo"
    return result
