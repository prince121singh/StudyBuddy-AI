from utils.gemini_client import client, MODEL_NAME


# =========================================================
# GENERIC GEMINI HELPER
# =========================================================
#
# NOTE: This previously used the deprecated `google.generativeai`
# SDK and the "gemini-1.5-flash" model, which Google shut down
# in 2026 (calls would 404). It now shares the same client and
# model as summarizer.py / quiz_generator.py / flashcards.py.
#
# Nothing in the app currently imports this module — it's kept
# as a small generic helper for ad-hoc prompts.
# =========================================================

def ask_gemini(prompt):

    if not prompt or not str(prompt).strip():
        return ""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    return getattr(response, "text", "") or ""