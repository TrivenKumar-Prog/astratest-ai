from app.engine import evaluate_response, mock_ai_response

def test_keyword_evaluator_passes_when_enough_keywords_match():
    score, status = evaluate_response("Refunds take five business days", "refunds, five business days, order")
    assert score > 0
    assert status == "PASS"

def test_keyword_evaluator_fails_when_no_keywords_match():
    score, status = evaluate_response("Hello there", "refund, shipping")
    assert score == 0
    assert status == "FAIL"

def test_mock_provider_returns_refund_guidance():
    assert "Refunds" in mock_ai_response("How do I request a refund?")
