import sys
import re
from pypdf import PdfReader

def read_resume_pdf(path: str):
    '''
    reads a pdf provided.
    @param path: str - path to pdf file.
    '''
    
    try: 
        reader = PdfReader(path)
    except FileNotFoundError:
        raise ValueError(f"Resume PDF not found: '{path}'")
    except Exception as e:
        raise ValueError(f"Could not open resume PDF '{path}': {e}")
    
    if len(reader.pages) > 2:
        print(
            f"Warning: resume has {len(reader.pages)} pages (expected ≤ 2).",
            file=sys.stderr,
        )
    

    text = "\n\n".join(page.extract_text() or "" for page in reader.pages)
    text = re.sub(r"(\n\s*){3,}", "\n\n", text)


    if len(text.strip()) < 200:
        raise ValueError(
            f"Extracted text from '{path}' is too short ({len(text.strip())} chars). "
            "The PDF may be image-based and require OCR."
        )

    if len(text) > 24_000:
        print(
            f"Warning: resume text truncated from {len(text)} to 24,000 characters.",
            file=sys.stderr,
        )
        text = text[:24_000]

    return text


def read_jd_text(path: str) -> str:
    try:
        with open(path, encoding="utf-8") as f:
            content = f.read()
    except FileNotFoundError:
        raise ValueError(f"Job description file not found: '{path}'")

    if len(content.strip()) < 100:
        raise ValueError(
            f"Job description in '{path}' is too short ({len(content.strip())} chars). "
            "Please provide a more complete job description (at least 100 characters)."
        )

    return content