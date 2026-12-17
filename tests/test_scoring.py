from app.utils.scoring import clamp_score
from app.services.evaluation_service import weighted_score


def test_weighted_score():
    scores = {
        "technical_correctness": 80,
        "relevance": 90,
        "explanation": 70,
        "reasoning": 80,
        "practical_examples": 60,
    }
    assert weighted_score(scores) == 78.0


def test_score_clamped():
    assert clamp_score(-10) == 0
    assert clamp_score(120) == 100
