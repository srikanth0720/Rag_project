from io import BytesIO
from pypdf import PdfReader

def extract_pdf_text(file_bytes):
    reader = PdfReader(BytesIO(file_bytes))
    page_texts = []

    for page in reader.pages:
        page_texts.append(page.extract_text() or "")

    return "\n".join(page_texts)
