import re


def clean_text(text: str) -> str:
    """
    Clean and normalise raw text extracted from a PDF.
    Removes excessive whitespace, page headers/footers noise,
    and normalises line breaks.
    """
    # Remove non-printable characters except newlines and tabs
    text = re.sub(r"[^\x20-\x7E\n\t]", " ", text)

    # Collapse multiple spaces into one
    text = re.sub(r" {2,}", " ", text)

    # Collapse more than 2 newlines into 2
    text = re.sub(r"\n{3,}", "\n\n", text)

    # Remove lines that are just dashes or underscores (form lines)
    text = re.sub(r"^[-_]{3,}\s*$", "", text, flags=re.MULTILINE)

    # Strip leading/trailing whitespace per line
    lines = [line.strip() for line in text.split("\n")]

    # Remove empty lines at the start and end
    text = "\n".join(lines).strip()

    return text


def truncate_for_llm(text: str, max_chars: int = 8000) -> str:
    """
    Truncate text to a safe length before sending to the LLM.
    GPT-4o handles ~128k tokens but we keep application text
    focused and cost-efficient.
    """
    if len(text) <= max_chars:
        return text
    return text[:max_chars] + "\n\n[Document truncated for processing]"
