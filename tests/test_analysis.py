from src.analysis import build_document_metrics, extract_keywords


def test_document_metrics():
    metrics = build_document_metrics("Alpha beta gamma. Delta epsilon.")
    assert metrics["words"] == 5
    assert metrics["sentences"] == 2
    assert metrics["reading_minutes"] == 1


def test_extract_keywords():
    keywords = extract_keywords(
        "Machine learning systems support machine learning teams.",
        limit=3,
    )
    assert "machine" in keywords
    assert "learning" in keywords
