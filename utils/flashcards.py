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
MAX_CARDS = 20
MAX_RETRIES = 1

ALLOWED_DIFFICULTIES = {
    "Easy",
    "Medium",
    "Hard"
}

ALLOWED_TYPES = {
    "definition",
    "concept",
    "comparison",
    "application",
    "reasoning",
    "fact"
}


# =========================================================
# CLEAN TEXT
# =========================================================

def clean_text(text):

    if not isinstance(text, str):
        return ""

    text = text.replace(
        "\x00",
        " "
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# =========================================================
# CLEAN GEMINI RESPONSE
# =========================================================

def clean_json_response(result):

    if not isinstance(result, str):
        return ""

    result = result.strip()

    # Remove Markdown code fences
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
# NORMALIZE CARD
# =========================================================

def normalize_card(card):

    if not isinstance(
        card,
        dict
    ):

        return None


    front = card.get(
        "front",
        ""
    )

    back = card.get(
        "back",
        ""
    )


    if not isinstance(
        front,
        str
    ):

        front = str(
            front
        ) if front else ""


    if not isinstance(
        back,
        str
    ):

        back = str(
            back
        ) if back else ""


    front = clean_text(
        front
    )

    back = clean_text(
        back
    )


    if len(front) < 3:
        return None

    if len(back) < 3:
        return None


    card_type = str(
        card.get(
            "type",
            "concept"
        )
    ).lower().strip()


    if card_type not in ALLOWED_TYPES:

        card_type = "concept"


    return {
        "front": front,
        "back": back,
        "type": card_type
    }


# =========================================================
# REMOVE DUPLICATES
# =========================================================

def remove_duplicate_cards(
    cards
):

    unique_cards = []

    seen = set()


    for card in cards:

        front_key = re.sub(
            r"[^a-z0-9]+",
            " ",
            card["front"].lower()
        ).strip()


        if not front_key:
            continue


        if front_key in seen:
            continue


        seen.add(
            front_key
        )

        unique_cards.append(
            card
        )


    return unique_cards


# =========================================================
# VALIDATE FLASHCARDS
# =========================================================

def validate_flashcards(
    cards
):

    if not isinstance(
        cards,
        list
    ):

        return []


    valid_cards = []


    for card in cards:

        normalized = normalize_card(
            card
        )


        if normalized:

            valid_cards.append(
                normalized
            )


    return remove_duplicate_cards(
        valid_cards
    )


# =========================================================
# DIFFICULTY INSTRUCTIONS
# =========================================================

def get_difficulty_instruction(
    difficulty
):

    instructions = {

        "Easy": """
Focus on:
- Basic definitions
- Important facts
- Simple explanations
- Direct recall
""",

        "Medium": """
Focus on:
- Concept understanding
- Relationships between ideas
- Exam-oriented revision
- Why and how questions
""",

        "Hard": """
Focus on:
- Deep conceptual understanding
- Application
- Comparison
- Reasoning
- Scenario-based revision
"""
    }


    return instructions[
        difficulty
    ]


# =========================================================
# BUILD PROMPT
# =========================================================

def build_prompt(
    text,
    card_count,
    difficulty
):

    difficulty_rules = (
        get_difficulty_instruction(
            difficulty
        )
    )


    return f"""
You are StudyBuddy AI, an expert AI study assistant.

Create exactly {card_count}
high-quality study flashcards from
the provided study notes.

DIFFICULTY:
{difficulty}

DIFFICULTY GUIDELINES:

{difficulty_rules}

FLASHCARD TYPES:

Choose the most suitable type:

- definition
- concept
- comparison
- application
- reasoning
- fact

RETURN EXACTLY THIS FORMAT:

[
  {{
    "front": "Question or concept",
    "back": "Clear and useful answer",
    "type": "concept"
  }}
]

STRICT RULES:

1. Return exactly {card_count} flashcards.
2. Every card MUST contain front, back and type.
3. Front must be concise.
4. Back must be clear and useful.
5. Use ONLY information from the study notes.
6. Never invent facts.
7. Avoid duplicate concepts.
8. Avoid nearly identical questions.
9. Match the requested difficulty.
10. Focus on important exam-relevant concepts.
11. Mix different flashcard types when possible.
12. Do not use Markdown.
13. Do not use code fences.
14. Do not add explanations.
15. Return ONLY the JSON array.

STUDY NOTES:

{text}
"""


# =========================================================
# GENERATE FLASHCARDS
# =========================================================

def generate_flashcards(
    text,
    card_count=8,
    difficulty="Medium"
):

    # -----------------------------------------------------
    # INPUT VALIDATION
    # -----------------------------------------------------

    if not isinstance(
        text,
        str
    ):

        return []


    text = clean_text(
        text
    )


    if not text:

        return []


    # -----------------------------------------------------
    # CARD COUNT
    # -----------------------------------------------------

    try:

        card_count = int(
            card_count
        )

    except (
        TypeError,
        ValueError
    ):

        card_count = 8


    card_count = max(
        1,
        min(
            card_count,
            MAX_CARDS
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


    if difficulty not in ALLOWED_DIFFICULTIES:

        difficulty = "Medium"


    # -----------------------------------------------------
    # LIMIT INPUT
    # -----------------------------------------------------

    text = text[
        :MAX_INPUT_LENGTH
    ]


    # -----------------------------------------------------
    # BUILD PROMPT
    # -----------------------------------------------------

    prompt = build_prompt(
        text,
        card_count,
        difficulty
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


            if not result:

                if attempt < MAX_RETRIES:

                    time.sleep(1)

                    continue

                return []


            # -------------------------------------------------
            # CLEAN RESPONSE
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

                raw_cards = json.loads(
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

            cards = validate_flashcards(
                raw_cards
            )


            # -------------------------------------------------
            # SUCCESS
            # -------------------------------------------------

            if len(cards) >= card_count:

                return cards[
                    :card_count
                ]


            # Gemini returned insufficient cards
            if attempt < MAX_RETRIES:

                time.sleep(1)

                continue


        except Exception as error:

            print(
                f"Flashcard generation error "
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