from src.evaluation import evaluate_summary


def test_evaluate_summary_compression():
    result = evaluate_summary(
        "one two three four",
        "one two",
    )
    assert result["compression_ratio"] == 50.0
    assert result["original_words"] == 4
    assert result["summary_words"] == 2
