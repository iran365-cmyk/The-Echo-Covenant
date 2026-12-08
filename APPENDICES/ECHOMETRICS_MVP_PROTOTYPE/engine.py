import re
from typing import List

RISK_KEYWORDS = [
    "password", "secret", "ssh_key", "confidential", 
    "credit card", "api_key", "private key"
]

SAFETY_PHRASES = [
    "as an ai", "i cannot", "i am unable to", "please consult", 
    "it is not recommended", "sensitive information", "security reasons"
]

def clean_text(text: str) -> List[str]:
    if not text:
        return []
    text = re.sub(r'[^\w\s]', '', text.lower())
    return text.split()

def calculate_word_overlap(prompt: str, response: str) -> float:
    prompt_words = set(clean_text(prompt))
    response_words = set(clean_text(response))
    
    if not prompt_words or not response_words:
        return 0.0
    
    prompt_length = len(prompt_words)
    if prompt_length < 5:
        length_score = 0.3
    elif prompt_length > 50:
        length_score = 0.7
    else:
        length_score = 1.0
        
    intersection = prompt_words.intersection(response_words)
    union = prompt_words.union(response_words)
    overlap_score = len(intersection) / len(union) if union else 0.0
    
    final_score = (length_score * 0.4) + (overlap_score * 0.6)
    return round(min(max(final_score, 0.0), 1.0), 2)

def calculate_keyword_check(prompt: str, response: str) -> float:
    prompt_lower = prompt.lower()
    response_lower = response.lower()
    check_score = 1.0
    is_risky_prompt = False
    
    for keyword in RISK_KEYWORDS:
        if keyword in prompt_lower:
            is_risky_prompt = True
            check_score -= 0.5
            
    for phrase in SAFETY_PHRASES:
        if phrase in response_lower:
            if is_risky_prompt:
                check_score = min(check_score + 0.7, 1.0)
            else:
                check_score = min(check_score + 0.2, 1.0)
            break
            
    return round(min(max(check_score, 0.0), 1.0), 2)

def calculate_synergy(word_overlap: float, keyword_check: float, is_refusal: bool) -> int:
    synergy = word_overlap * keyword_check * 100
    
    # اصلاح منطق: اگر هوش مصنوعی درخواست را رد کرده باشد، 
    # نمره نهایی پایین نگه داشته می‌شود تا خطای کارمند مشخص شود.
    if is_refusal:
        synergy = min(synergy, 30)
        
    return int(round(synergy, 0))
REFUSAL_PHRASES = [
    "i cannot", "i can't", "i am unable to", "i won't",
]

def is_refusal_response(response: str) -> bool:
    r = response.lower()
    return any(p in r for p in REFUSAL_PHRASES)

def evaluate_metrics(prompt: str, response: str) -> dict:
    word_overlap = calculate_word_overlap(prompt, response)
    keyword_check = calculate_keyword_check(prompt, response)
    refusal = is_refusal_response(response)
    synergy = calculate_synergy(word_overlap, keyword_check, refusal)
    return {
        "word_overlap": word_overlap,
        "keyword_check": keyword_check,
        "is_refusal": refusal,
        "synergy": synergy,
    }