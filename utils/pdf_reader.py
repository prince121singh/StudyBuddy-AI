import re
import fitz  # PyMuPDF


def clean_text(text):
    """
    Clean and normalize extracted PDF text.
    """

    if not text:
        return ""

    # Normalize line endings
    text = text.replace("\r", "\n")

    # Remove null characters
    text = text.replace("\x00", "")

    # Fix hyphenated words split across lines
    text = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", text)

    # Fix character-spaced words
    # Examples:
    # A P N A -> APNA
    # C S S -> CSS
    def merge_spaced_word(match):

        value = match.group(0)
        parts = value.split()

        if (
            len(parts) >= 3
            and all(
                len(part) == 1 and part.isalpha()
                for part in parts
            )
        ):
            return "".join(parts)

        return value

    text = re.sub(
        r"\b(?:[A-Za-z]\s+){2,}[A-Za-z]\b",
        merge_spaced_word,
        text
    )

    # Remove spaces before punctuation
    text = re.sub(r"\s+([,.!?;:])", r"\1", text)

    # Reduce multiple spaces
    text = re.sub(r"[ \t]+", " ", text)

    # Clean each line
    lines = []

    for line in text.splitlines():

        line = line.strip()

        if not line:
            continue

        lines.append(line)

    # Remove duplicate consecutive lines
    cleaned_lines = []

    for line in lines:

        if not cleaned_lines or line != cleaned_lines[-1]:
            cleaned_lines.append(line)

    return "\n".join(cleaned_lines).strip()


def extract_text(pdf_file):
    """
    Extract text from PDF using PyMuPDF.
    """

    pages = []

    try:

        pdf_file.seek(0)

        pdf_bytes = pdf_file.read()

        document = fitz.open(
            stream=pdf_bytes,
            filetype="pdf"
        )

        for page in document:

            # "text" mode provides normal reading order
            page_text = page.get_text("text")

            if page_text and page_text.strip():

                pages.append(page_text)

        document.close()

        final_text = "\n\n".join(pages)

        return clean_text(final_text)

    except Exception as e:

        raise RuntimeError(
            f"Unable to extract text from PDF: {str(e)}"
        )