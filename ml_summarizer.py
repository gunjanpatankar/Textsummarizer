import re
from collections import Counter

def split_sentences(text):
    sentences = re.split(r'(?<=[।.!?]) +', text)
    return [s.strip() for s in sentences if s.strip()]

def detect_language(text):
    for ch in text:
        if '\u0900' <= ch <= '\u097F':
            return 'hi'
        elif '\u0A80' <= ch <= '\u0AFF':
            return 'gu'
    return 'en'

def ml_summary(text, ratio=0.3):
    sentences = split_sentences(text)
    if len(sentences) <= 2:
        return text

    words = re.findall(r'\w+', text.lower())
    freq = Counter(words)

    scores = {}
    for s in sentences:
        scores[s] = sum(freq[w] for w in re.findall(r'\w+', s.lower()))

    ranked = sorted(scores, key=scores.get, reverse=True)
    limit = max(1, int(len(sentences) * ratio))
    selected = set(ranked[:limit])

    return " ".join(s for s in sentences if s in selected)
