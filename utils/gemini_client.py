import os

from dotenv import load_dotenv
from google import genai


# =========================================================
# ENVIRONMENT
# =========================================================

load_dotenv()


# =========================================================
# API KEY
# =========================================================

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY not found. "
        "Please add GEMINI_API_KEY to your .env file."
    )


# =========================================================
# GEMINI CLIENT
# =========================================================

client = genai.Client(
    api_key=API_KEY
)


# =========================================================
# MODEL
# =========================================================

MODEL_NAME = "gemini-3.6-flash"


# =========================================================
# ERROR DETECTION
# =========================================================

def is_quota_error(error):
    """
    Detect Gemini quota / rate-limit errors.

    Returns:
        True  -> quota/rate limit error
        False -> other error
    """

    error_text = str(error).lower()

    quota_keywords = [
        "resource_exhausted",
        "quota exceeded",
        "quota",
        "429",
        "rate limit",
        "too many requests",
        "generate_content_free_tier_requests"
    ]

    return any(
        keyword in error_text
        for keyword in quota_keywords
    )


# =========================================================
# FRIENDLY ERROR MESSAGE
# =========================================================

def friendly_error_message(error):
    """
    Convert Gemini's raw error into a clean
    user-friendly message.
    """

    error_text = str(error)

    lower_error = error_text.lower()


    # -----------------------------------------------------
    # QUOTA ERROR
    # -----------------------------------------------------

    if is_quota_error(error):

        return (
            "⚠️ Gemini AI usage limit has been reached.\n\n"
            "The free Gemini API quota for this project "
            "is currently exhausted. Please try again "
            "after the quota resets."
        )


    # -----------------------------------------------------
    # API KEY / PERMISSION
    # -----------------------------------------------------

    if (
        "permission_denied" in lower_error
        or "api key" in lower_error
        or "401" in lower_error
        or "403" in lower_error
    ):

        return (
            "🔐 Gemini API authentication failed.\n\n"
            "Please check your GEMINI_API_KEY "
            "in the .env file."
        )


    # -----------------------------------------------------
    # TIMEOUT
    # -----------------------------------------------------

    if (
        "deadline_exceeded" in lower_error
        or "timeout" in lower_error
        or "timed out" in lower_error
    ):

        return (
            "⏳ Gemini took too long to respond.\n\n"
            "Please try again."
        )


    # -----------------------------------------------------
    # SERVER ERROR
    # -----------------------------------------------------

    if (
        "internal" in lower_error
        or "500" in lower_error
        or "503" in lower_error
        or "unavailable" in lower_error
    ):

        return (
            "⚠️ Gemini AI is temporarily unavailable.\n\n"
            "Please try again in a moment."
        )


    # -----------------------------------------------------
    # GENERIC ERROR
    # -----------------------------------------------------

    return (
        "❌ Something went wrong while contacting "
        "Gemini AI.\n\n"
        "Please try again."
    )


# =========================================================
# SAFE GEMINI REQUEST
# =========================================================

def generate_content(prompt):
    """
    Centralized Gemini request function.

    All AI modules can use this function instead of
    directly calling client.models.generate_content().

    This keeps API handling in one place.
    """

    if not prompt or not str(prompt).strip():

        raise ValueError(
            "Gemini prompt cannot be empty."
        )


    try:

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        return response


    except Exception as error:

        # Print technical error for developer debugging
        print(
            f"[Gemini Error] {type(error).__name__}: {error}"
        )

        # Raise a clean application-level error
        raise RuntimeError(
            friendly_error_message(error)
        ) from error


# =========================================================
# GET RESPONSE TEXT
# =========================================================

def get_response_text(response):
    """
    Safely extract text from Gemini response.
    """

    if not response:

        return ""


    result = getattr(
        response,
        "text",
        None
    )


    if not result:

        return ""


    return str(result).strip()


# =========================================================
# MODULE TEST
# =========================================================

if __name__ == "__main__":

    print("===================================")
    print(" StudyBuddy AI - Gemini Client")
    print("===================================")

    print(
        f"Model: {MODEL_NAME}"
    )

    print(
        "API Key: "
        + (
            "Loaded ✅"
            if API_KEY
            else "Missing ❌"
        )
    )