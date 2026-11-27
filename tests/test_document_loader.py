from src.document_loader import clean_text, load_document


def test_clean_text_normalizes_whitespace():
    assert clean_text("  Alpha \n\n beta   gamma ") == "Alpha\n\nbeta gamma"


def test_load_txt_document():
    result = load_document(b"Executive summary.\n\nKey findings.", "report.txt")
    assert result == "Executive summary.\n\nKey findings."


def test_load_document_rejects_unknown_format():
    try:
        load_document(b"test", "report.csv")
    except ValueError as exc:
        assert "Unsupported" in str(exc)
    else:
        raise AssertionError("Expected unsupported format to raise ValueError")
