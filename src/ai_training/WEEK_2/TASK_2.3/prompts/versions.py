"""
Six versions of a JSON-extraction prompt, each changing exactly ONE thing
from the version before it. Run against the same fixed test message so
the comparison is fair — same input, only the prompt changes.

The test message is deliberately messy: it has a name embedded mid-sentence,
an ambiguous date format, and an email that could be mistaken for other
text, specifically to stress-test extraction reliability.
"""

TEST_MESSAGE = (
    "hey it's Divyadharshini here (divya27@gmail.com), sorry for the late "
    "reply. can we push our call to 03/04? also loop in my colleague "
    "sarah if you can, not sure her email off hand"
)

VERSIONS = [
    {
        "version": 1,
        "change": "Baseline — bare instruction, no format specified at all.",
        "prompt": (
            "Extract the name, email, and requested date from this message: "
            f"{TEST_MESSAGE}"
        ),
    },
    {
        "version": 2,
        "change": "Added explicit instruction to output JSON.",
        "prompt": (
            "Extract the name, email, and requested date from this message "
            f"and return it as JSON: {TEST_MESSAGE}"
        ),
    },
    {
        "version": 3,
        "change": "Added delimiter tags around the message (2.20), separating "
                   "instruction from data.",
        "prompt": (
            "Extract the name, email, and requested date from the message "
            "below and return it as JSON.\n\n"
            f"<message>\n{TEST_MESSAGE}\n</message>"
        ),
    },
    {
        "version": 4,
        "change": "DELIBERATE NEGATIVE INSTRUCTION (2.21) — added 'do not "
                   "include any commentary or explanation' and 'do not wrap "
                   "in markdown code fences'. Testing whether negative "
                   "framing helps or backfires.",
        "prompt": (
            "Extract the name, email, and requested date from the message "
            "below and return it as JSON. Do not include any commentary or "
            "explanation. Do not wrap the JSON in markdown code fences.\n\n"
            f"<message>\n{TEST_MESSAGE}\n</message>"
        ),
    },
    {
        "version": 5,
        "change": "Replaced negative instructions with a positive constraint "
                   "+ one-shot example (2.18) showing the exact desired "
                   "output shape.",
        "prompt": (
            "Extract structured data from the message below and return "
            "ONLY a JSON object in exactly this shape, nothing else:\n\n"
            'Example: {"name": "Alex Lee", "email": "alex@example.com", '
            '"date": "2026-01-15"}\n\n'
            f"<message>\n{TEST_MESSAGE}\n</message>"
        ),
    },
    {
        "version": 6,
        "change": "Added explicit handling instructions for missing/ambiguous "
                   "fields (sarah's missing email, ambiguous 03/04 date "
                   "format) — addresses 'assumed context' failure (2.24).",
        "prompt": (
            "Extract structured data from the message below and return "
            "ONLY a JSON object in exactly this shape, nothing else:\n\n"
            'Example: {"name": "Alex Lee", "email": "alex@example.com", '
            '"date": "2026-01-15"}\n\n'
            "If a field is mentioned but no value is given (e.g. someone's "
            "email is referenced but not stated), use null for that field. "
            "If a date is ambiguous between formats, use ISO 8601 "
            "(YYYY-MM-DD) and assume the current year is 2026.\n\n"
            f"<message>\n{TEST_MESSAGE}\n</message>"
        ),
    },
]