import time

from utils.gemini_client import (
    generate_content,
    get_response_text,
    friendly_error_message,
    is_quota_error
)


# =========================================================
# CONSTANTS
# =========================================================

MAX_INPUT_LENGTH = 12000
MAX_RETRIES = 1


# =========================================================
# BUILD PROMPT
# =========================================================

def build_prompt(text):

    return f"""
You are StudyBuddy AI, an expert study assistant.

Create a clear, useful and exam-friendly summary
from the study notes below.

REQUIREMENTS:

- Use simple student-friendly language.
- Keep important concepts and definitions.
- Remove unnecessary repetition.
- Organize the summary using headings and bullet points.
- Highlight important exam-relevant points.
- Do not add information that is not present in the notes.
- Keep the summary concise but useful.
- Do not mention that you are an AI.
- Do not include a separate introduction or conclusion unless
  it is useful for understanding the notes.

STUDY NOTES:

{text}
"""


# =========================================================
# GENERATE SUMMARY
# =========================================================

def generate_summary(text):

    # -----------------------------------------------------
    # INPUT VALIDATION
    # -----------------------------------------------------

    if not text or not isinstance(text, str):

        return (
            "❌ No study text was found."
        )


    text = text.strip()


    if not text:

        return (
            "❌ No study text was found."
        )


    # -----------------------------------------------------
    # LIMIT INPUT SIZE
    # -----------------------------------------------------

    text = text[:MAX_INPUT_LENGTH]


    # -----------------------------------------------------
    # BUILD PROMPT
    # -----------------------------------------------------

    prompt = build_prompt(
        text
    )


    # -----------------------------------------------------
    # GEMINI REQUEST
    # -----------------------------------------------------

    for attempt in range(
        MAX_RETRIES + 1
    ):

        try:

            response = generate_content(
                prompt
            )


            result = get_response_text(
                response
            )


            # -------------------------------------------------
            # EMPTY RESPONSE
            # -------------------------------------------------

            if not result:

                if attempt < MAX_RETRIES:

                    time.sleep(1)

                    continue

                return (
                    "⚠️ Gemini returned an empty response. "
                    "Please try again."
                )


            # -------------------------------------------------
            # SUCCESS
            # -------------------------------------------------

            return result


        except Exception as error:

            print(
                f"Summary generation error "
                f"(attempt {attempt + 1}): {error}"
            )


            # -------------------------------------------------
            # QUOTA ERROR
            # -------------------------------------------------

            if is_quota_error(error):

                return friendly_error_message(
                    error
                )


            # -------------------------------------------------
            # OTHER ERROR
            # -------------------------------------------------

            if attempt < MAX_RETRIES:

                time.sleep(1)

                continue


            return friendly_error_message(
                error
            )


    # -----------------------------------------------------
    # FINAL FALLBACK
    # -----------------------------------------------------

    return (
        "❌ Unable to generate the summary right now. "
        "Please try again later."
    )