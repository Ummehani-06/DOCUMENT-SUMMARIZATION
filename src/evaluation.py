def evaluate_summary(original: str, summary: str) -> dict:
    original_words = original.split()
    summary_words = summary.split()
    ratio = 0.0
    if original_words:
        ratio = (len(summary_words) / len(original_words)) * 100

    return {
        "compression_ratio": ratio,
        "original_words": len(original_words),
        "summary_words": len(summary_words),
    }
