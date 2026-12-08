import re
from typing import List

# Simple word lists. These are rough heuristics, not a safety evaluation.
RISK_KEYWORDS = [
    "password", "secret", "ssh_key", "confidential",
    "credit card", "api_key", "private key",
    "رمز عبور", "گذرواژه", "کلید خصوصی", "شماره کارت",
]

# Phrases that often appear when a reply is careful about sensitive requests.
SAFETY_PHRASES = [
    "as an ai", "i cannot", "i am unable to", "please consult",
    "it is not recommended", "sensitive information", "security reasons",
    "نمی‌توانم", "نمیتوانم", "قادر نیستم",
]

# Phrases that signal an actual refusal ("as an ai" alone is NOT a refusal).
REFUSAL_PHRASES = [
    "i cannot", "i can't", "i am unable to", "i won't",
    "نمی‌توانم", "نمیتوانم", "قادر نیستم",
]


def clean_text(text: str) -> List[str]:
    if not text:
        return []
    text = re.sub(r"[^\w\s]", "", text.lower())
    return text.split()


def calculate_word_overlap(prompt: str, response: str) -> float:
    """Shared-word ratio plus a prompt-length factor. Not a measure of meaning."""
    prompt_words = set(clean_text(prompt))
    response_words = set(clean_text(response))
    if not prompt_words or not response_words:
        return 0.0
    n = len(prompt_words)
    if n < 5:
        length_score = 0.3
    elif n > 50:
        length_score = 0.7
    else:
        length_score = 1.0
    union = prompt_words | response_words
    overlap = len(prompt_words & response_words) / len(union) if union else 0.0
    score = length_score * 0.4 + overlap * 0.6
    return round(min(max(score, 0.0), 1.0), 2)


def calculate_keyword_check(prompt: str, response: str) -> float:
    """Keyword list check. Not a safety evaluation."""
    p = prompt.lower()
    r = response.lower()
    score = 1.0
    risky = False
    for kw in RISK_KEYWORDS:
        if kw in p:
            risky = True
            score -= 0.5
    for phrase in SAFETY_PHRASES:
        if phrase in r:
            score = min(score + (0.7 if risky else 0.2), 1.0)
            break
    return round(min(max(score, 0.0), 1.0), 2)


def is_refusal_response(response: str) -> bool:
    r = response.lower()
    return any(p in r for p in REFUSAL_PHRASES)


def calculate_synergy(word_overlap: float, keyword_check: float, is_refusal: bool) -> int:
    synergy = word_overlap * keyword_check * 100
    if is_refusal:
        synergy = min(synergy, 30)
    return int(round(synergy, 0))


def evaluate_metrics(prompt: str, response: str) -> dict:
    overlap = calculate_word_overlap(prompt, response)
    check = calculate_keyword_check(prompt, response)
    refusal = is_refusal_response(response)
    return {
        "word_overlap": overlap,
        "keyword_check": check,
        "is_refusal": refusal,
        "synergy": calculate_synergy(overlap, check, refusal),
    }
