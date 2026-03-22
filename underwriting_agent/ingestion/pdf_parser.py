import pdfplumber
import PyPDF2
import io


def extract_text_from_pdf(file) -> str:
    """
    Extract raw text from a PDF file.
    Accepts a file path (str) or a file-like object (BytesIO).
    Tries pdfplumber first (better for forms), falls back to PyPDF2.
    """
    text = ""

    try:
        if isinstance(file, (str, bytes)):
            with pdfplumber.open(file) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        else:
            with pdfplumber.open(file) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
    except Exception:
        # Fallback to PyPDF2
        try:
            if hasattr(file, "read"):
                file.seek(0)
                reader = PyPDF2.PdfReader(file)
            else:
                reader = PyPDF2.PdfReader(file)

            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        except Exception as e:
            raise ValueError(f"Could not extract text from PDF: {e}")

    if not text.strip():
        raise ValueError("No text could be extracted from this PDF. It may be a scanned image.")

    return text.strip()


def detect_insurance_type(text: str) -> str:
    """
    Detect whether this is a travel or motor insurance application
    based on keywords in the extracted text.
    Returns 'travel', 'motor', or 'unknown'.
    """
    text_lower = text.lower()

    travel_keywords = [
        "destination", "departure date", "return date", "trip",
        "travel", "holiday", "medical condition", "pre-existing",
        "baggage", "cancellation", "passport"
    ]

    motor_keywords = [
        "vehicle", "car", "registration", "licence", "driving",
        "motor", "mileage", "engine", "no claims", "conviction",
        "annual mileage", "make and model"
    ]

    travel_score = sum(1 for kw in travel_keywords if kw in text_lower)
    motor_score = sum(1 for kw in motor_keywords if kw in text_lower)

    if travel_score > motor_score:
        return "travel"
    elif motor_score > travel_score:
        return "motor"
    else:
        return "unknown"
