from src.summarizer import SummarizationEngine, _split_text


def test_split_text_keeps_short_document_together():
    assert _split_text("Short document") == ["Short document"]


def test_extractive_summary_returns_source_sentence_text():
    engine = SummarizationEngine("unused/model")
    text = (
        "Cloud computing improves resource scalability for organizations. "
        "Security teams monitor cloud infrastructure continuously. "
        "Automated systems reduce operational costs and improve reliability."
    )

    summary = engine._extractive_summary(text, detailed=False)

    assert summary
    assert all(sentence in text for sentence in summary.split(". ") if sentence)


def test_detailed_fallback_preserves_more_sentences_than_balanced():
    engine = SummarizationEngine("unused/model")
    text = " ".join(
        f"Researchers reported important finding number {index} about the study."
        for index in range(20)
    )

    balanced = engine._extractive_summary(text, detailed=False)
    detailed = engine._extractive_summary(text, detailed=True)

    assert len(detailed.split(". ")) > len(balanced.split(". "))


def test_long_document_keeps_a_summary_from_each_chunk():
    class FakeSummarizer:
        def __init__(self):
            self.calls = []

        def __call__(self, chunk, **kwargs):
            self.calls.append((chunk, kwargs))
            return [{"summary_text": f"Key point {len(self.calls)}."}]

    engine = SummarizationEngine("unused/model")
    fake_summarizer = FakeSummarizer()
    engine._summarizer = fake_summarizer
    text = " ".join(
        f"Section {index} contains a meaningful detail about this document."
        for index in range(100)
    )

    summary = engine._transformer_summary(text, detailed=False)

    assert len(fake_summarizer.calls) == len(_split_text(text))
    for index in range(1, len(fake_summarizer.calls) + 1):
        assert f"Key point {index}." in summary


def test_output_budget_grows_with_source_chunk_length():
    class FakeSummarizer:
        def __init__(self):
            self.max_lengths = []

        def __call__(self, chunk, **kwargs):
            self.max_lengths.append(kwargs["max_length"])
            return [{"summary_text": "The key points are retained."}]

    engine = SummarizationEngine("unused/model")
    fake_summarizer = FakeSummarizer()
    engine._summarizer = fake_summarizer

    engine._transformer_summary(" ".join(["word"] * 100), detailed=False)
    engine._transformer_summary(" ".join(["word"] * 300), detailed=False)

    assert fake_summarizer.max_lengths[1] > fake_summarizer.max_lengths[0]
