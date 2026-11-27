import re
from collections import Counter


def build_document_metrics(text: str) -> dict:
    words = re.findall(r"\b[\w'-]+\b", text)
    sentences = [sentence for sentence in re.split(r"[.!?]+", text) if sentence.strip()]
    return {
        "words": len(words),
        "sentences": len(sentences),
        "reading_minutes": max(1, round(len(words) / 200)),
    }


def extract_keywords(text: str, limit: int = 12) -> list[str]:
    stop_words = {
        "a", "an", "and", "are", "as", "at", "be", "been", "but", "by",
        "for", "from", "has", "had", "he", "her", "his", "in", "is", "it",
        "its", "of", "on", "or", "that", "the", "their", "there", "this",
        "to", "was", "were", "which", "with",
    }
    words = re.findall(r"[A-Za-z][A-Za-z'-]{3,}", text.lower())
    frequencies = Counter(word for word in words if word not in stop_words)
    return [word for word, _ in frequencies.most_common(limit)]
