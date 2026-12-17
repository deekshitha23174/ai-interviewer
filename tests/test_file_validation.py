from app.utils.file_validation import validate_pdf_signature


def test_pdf_signature():
    assert validate_pdf_signature(b"%PDF-1.7")
    assert not validate_pdf_signature(b"not-a-pdf")
