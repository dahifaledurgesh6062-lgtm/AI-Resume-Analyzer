from io import BytesIO
from PyPDF2 import PdfReader


def extract_text_from_pdf(uploaded_file):
    reader = PdfReader(BytesIO(uploaded_file.getvalue()))
    if reader.is_encrypted:
        raise ValueError('Password-protected PDFs are not supported.')
    if len(reader.pages) > 15:
        raise ValueError('Please upload a resume of 15 pages or fewer.')
    text = '\n'.join(page.extract_text() or '' for page in reader.pages)
    if len(text.strip()) < 80:
        raise ValueError('Very little text found. Please use a text-based PDF, not a scanned image.')
    return text[:35000]
