import json
import re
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
MAX_QUESTIONS = 15


# =========================================================
# CLEAN GEMINI RESPONSE
# =========================================================

def clean_json_response(result):

    if not isinstance(result, str):
        return ""

    result = result.strip()

    # Remove markdown code fences
    result = re.sub(
        r"^```(?:json)?\s*",
        "",
        result,
        flags=re.IGNORECASE
    )

    result = re.sub(
        r"\s*```$",
        "",
        result
    )

    result = result.strip()

    # Extract JSON array
    start = result.find("[")
    end = result.rfind("]")

    if start != -1 and end != -1:

        result = result[
            start:end + 1
        ]

    return result.strip()


# =========================================================
# VALIDATE QUIZ
# =========================================================

def validate_quiz(quiz):

    if not isinstance(quiz, list):
        return []

    valid_questions = []

    for item in quiz:

        if not isinstance(item, dict):
            continue

        question = item.get(
            "question"
        )

        options = item.get(
            "options"
        )

        answer = item.get(
            "answer"
        )


        # -------------------------------------------------
        # QUESTION
        # -------------------------------------------------

        if not isinstance(
            question,
            str
        ):

            continue

        question = question.strip()

        if not question:
            continue


        # -------------------------------------------------
        # OPTIONS
        # -------------------------------------------------

        if not isinstance(
            options,
            list
        ):

            continue

        cleaned_options = []

        for option in options:

            if not isinstance(
                option,
                str
            ):

                continue

            option = option.strip()

            if option:
                cleaned_options.append(
                    option
                )


        # Exactly 4 options
        if len(cleaned_options) != 4:
            continue


        # No duplicate options
        if len(
            set(cleaned_options)
        ) != 4:

            continue


        # -------------------------------------------------
        # ANSWER
        # -------------------------------------------------

        if not isinstance(
            answer,
            str
        ):

            continue

        answer = answer.strip()


        # Convert A/B/C/D into actual option
        if answer.upper() in [
            "A",
            "B",
            "C",
            "D"
        ]:

            index = (
                ord(
                    answer.upper()
                )
                - ord("A")
            )

            answer = cleaned_options[
                index
            ]


        # Answer must match an option
        if answer not in cleaned_options:
            continue


        valid_questions.append(
            {
                "question": question,
                "options": cleaned_options,
                "answer": answer
            }
        )


    return valid_questions


# =========================================================
# REMOVE DUPLICATE QUESTIONS
# =========================================================

def remove_duplicate_questions(
    questions
):

    unique_questions = []

    seen = set()

    for question in questions:

        question_text = question[
            "question"
        ]

        normalized = re.sub(
            r"[^a-z0-9]+",
            " ",
            question_text.lower()
        ).strip()


        if not normalized:
            continue


        if normalized in seen:
            continue


        seen.add(
            normalized
        )

        unique_questions.append(
            question
        )


    return unique_questions


# =========================================================
# BUILD PROMPT
# =========================================================

def build_prompt(
    text,
    question_count,
    difficulty
):

    difficulty_rules = {

        "Easy": """
- Focus on definitions and basic facts.
- Questions should be straightforward.
- Avoid complicated reasoning.
""",

        "Medium": """
- Test conceptual understanding.
- Include why/how questions.
- Include moderate reasoning.
- Focus on exam-oriented concepts.
""",

        "Hard": """
- Test deep understanding.
- Include application and comparison.
- Include reasoning-based questions.
- Use challenging but note-based questions.
"""
    }


    return f"""
You are StudyBuddy AI, an expert exam quiz generator.

Create exactly {question_count} multiple-choice questions
from the study notes provided below.

DIFFICULTY:
{difficulty}

DIFFICULTY RULES:

{difficulty_rules[difficulty]}

RETURN FORMAT:

[
  {{
    "question": "Question text",
    "options": [
      "Option A",
      "Option B",
      "Option C",
      "Option D"
    ],
    "answer": "Correct option text"
  }}
]

STRICT RULES:

1. Return exactly {question_count} questions.
2. Every question must have exactly 4 options.
3. Every option must be a string.
4. Only one option can be correct.
5. The answer must exactly match one option.
6. Do not use A/B/C/D as the answer.
7. Use ONLY information from the study notes.
8. Never invent facts.
9. Avoid duplicate questions.
10. Avoid questions with nearly identical wording.
11. Questions must match the requested difficulty.
12. Focus on important exam-relevant concepts.
13. Do not include explanations.
14. Do not use Markdown.
15. Do not use code fences.
16. Return ONLY the JSON array.

STUDY NOTES:

{text}
"""


# =========================================================
# GENERATE QUIZ
# =========================================================

def generate_quiz(
    text,
    question_count=5,
    difficulty="Medium"
):

    # -----------------------------------------------------
    # INPUT VALIDATION
    # -----------------------------------------------------

    if not text or not isinstance(
        text,
        str
    ):

        return []


    text = text.strip()


    if not text:
        return []


    # -----------------------------------------------------
    # QUESTION COUNT
    # -----------------------------------------------------

    try:

        question_count = int(
            question_count
        )

    except (
        TypeError,
        ValueError
    ):

        question_count = 5


    question_count = max(
        1,
        min(
            question_count,
            MAX_QUESTIONS
        )
    )


    # -----------------------------------------------------
    # DIFFICULTY
    # -----------------------------------------------------

    if not isinstance(
        difficulty,
        str
    ):

        difficulty = "Medium"


    difficulty = difficulty.capitalize()


    if difficulty not in [
        "Easy",
        "Medium",
        "Hard"
    ]:

        difficulty = "Medium"


    # -----------------------------------------------------
    # LIMIT INPUT
    # -----------------------------------------------------

    text = text[:MAX_INPUT_LENGTH]


    # -----------------------------------------------------
    # BUILD PROMPT
    # -----------------------------------------------------

    prompt = build_prompt(
        text,
        question_count,
        difficulty
    )


    # -----------------------------------------------------
    # REQUEST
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


            if not result:

                if attempt < MAX_RETRIES:

                    time.sleep(1)

                    continue

                return []


            # -------------------------------------------------
            # CLEAN JSON
            # -------------------------------------------------

            result = clean_json_response(
                result
            )


            if not result:
                return []


            # -------------------------------------------------
            # PARSE JSON
            # -------------------------------------------------

            try:

                raw_quiz = json.loads(
                    result
                )

            except json.JSONDecodeError:

                if attempt < MAX_RETRIES:

                    time.sleep(1)

                    continue

                return []


            # -------------------------------------------------
            # VALIDATE
            # -------------------------------------------------

            quiz = validate_quiz(
                raw_quiz
            )


            # -------------------------------------------------
            # REMOVE DUPLICATES
            # -------------------------------------------------

            quiz = remove_duplicate_questions(
                quiz
            )


            # -------------------------------------------------
            # SUCCESS
            # -------------------------------------------------

            if len(quiz) >= question_count:

                return quiz[
                    :question_count
                ]


            # Gemini returned insufficient questions
            if attempt < MAX_RETRIES:

                time.sleep(1)

                continue


        except Exception as error:

            print(
                f"Quiz generation error "
                f"(attempt {attempt + 1}): {error}"
            )


            # -------------------------------------------------
            # QUOTA ERROR
            # -------------------------------------------------

            if is_quota_error(
                error
            ):

                print(
                    "Gemini quota reached. "
                    "Stopping retries."
                )

                return []


            # -------------------------------------------------
            # OTHER ERROR
            # -------------------------------------------------

            if attempt < MAX_RETRIES:

                time.sleep(1)

                continue


            print(
                friendly_error_message(
                    error
                )
            )


    return []