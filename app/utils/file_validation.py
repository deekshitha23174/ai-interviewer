def validate_pdf_signature(content: bytes) -> bool:
    return content.startswith(b"%PDF-")
