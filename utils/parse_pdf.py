from PyPDF2 import PdfReader


def get_file_contents(file) -> str:
    """Extract text from a PDF file.

    Args:
        file: A file-like object representing the PDF file.
    Returns:
        str: The extracted text from the PDF.
    """
    pdf_reader = PdfReader(file)
    content = "\n\n".join([i.extract_text().replace('\n', ' ').replace('●', '') for i in pdf_reader.pages])
    return content