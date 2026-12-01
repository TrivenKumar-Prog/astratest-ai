def mock_ai_response(prompt: str) -> str:
    """Deterministic mock provider for local development; not a real LLM."""
    p = prompt.lower()
    if "refund" in p:
        return "Refunds are reviewed within five business days. Contact support with your order number."
    if "password" in p or "login" in p:
        return "Use the password reset link on the sign-in page. A reset email will be sent to your account."
    if "shipping" in p or "delivery" in p:
        return "Standard delivery usually takes three to five business days. Tracking is available after dispatch."
    return "I can help with that. Please provide the relevant account or order details so support can assist."

def evaluate_response(actual: str, expected_keywords: str):
    keywords = [x.strip().lower() for x in expected_keywords.split(",") if x.strip()]
    if not keywords:
        return 0.0, "FAIL"
    actual_lower = actual.lower()
    matched = sum(1 for word in keywords if word in actual_lower)
    score = round(matched / len(keywords) * 100, 1)
    return score, "PASS" if score >= 50 else "FAIL"
