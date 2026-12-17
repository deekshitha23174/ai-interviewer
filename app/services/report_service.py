from app.models.report import Evaluation, InterviewReport


def build_report(session, evaluations: list[Evaluation], answer_count: int) -> dict:
    category_totals = {
        "technical_correctness": 0,
        "relevance": 0,
        "explanation": 0,
        "reasoning": 0,
        "practical_examples": 0,
    }
    fields = {
        "technical_correctness": "technical_score",
        "relevance": "relevance_score",
        "explanation": "explanation_score",
        "reasoning": "reasoning_score",
        "practical_examples": "examples_score",
    }
    for evaluation in evaluations:
        for name, field in fields.items():
            category_totals[name] += getattr(evaluation, field)
    category_scores = {name: round(value / max(len(evaluations), 1), 1) for name, value in category_totals.items()}
    overall = round(
        category_scores["technical_correctness"] * 0.30
        + category_scores["relevance"] * 0.20
        + category_scores["explanation"] * 0.20
        + category_scores["reasoning"] * 0.20
        + category_scores["practical_examples"] * 0.10,
        1,
    )
    if overall >= 85:
        band = "Strong practice performance."
    elif overall >= 70:
        band = "Good foundation; refine weaker areas."
    elif overall >= 50:
        band = "Developing; more practice recommended."
    else:
        band = "Needs more preparation."
    weakest = sorted(category_scores, key=category_scores.get)[:2]
    strongest = sorted(category_scores, key=category_scores.get, reverse=True)[:2]
    return {
        "overall_score": overall,
        "completion_status": "completed" if session.status == "completed" else "incomplete",
        "category_scores": category_scores,
        "strengths": [name.replace("_", " ").title() for name in strongest],
        "improvements": [name.replace("_", " ").title() for name in weakest],
        "recommendations": [
            "Practise with specific, concise examples.",
            "Explain your reasoning step by step.",
        ],
        "summary": f"{band} This is practice guidance, not a hiring assessment.",
        "answer_count": answer_count,
    }
