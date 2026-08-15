import unittest
from datetime import date

from content_factory import (
    ValidationError,
    build_brief,
    generate_clarifying_questions,
    validate_brief_payload,
)


class TestIntake(unittest.TestCase):
    def test_generate_clarifying_questions_for_partial_query(self):
        raw_query = "I want a family trip to Bali."
        questions = generate_clarifying_questions(raw_query)

        self.assertEqual(len(questions), 3)
        self.assertEqual(questions[0][0], "travel_dates")
        self.assertEqual(questions[1][0], "budget_tier")
        self.assertEqual(questions[2][0], "pace")

    def test_build_brief_from_raw_query(self):
        raw_query = (
            "I want a relaxed family trip to Kyoto from April 10 to April 15 2026 "
            "with a mid-tier budget."
        )
        brief = build_brief(raw_query, answers={})

        self.assertEqual(brief.destination.lower(), "kyoto")
        self.assertEqual(brief.budget_tier, "mid-tier")
        self.assertEqual(brief.group_type, "family")
        self.assertEqual(brief.pace, "relaxed")
        self.assertEqual(brief.start_date, date(2026, 4, 10))
        self.assertEqual(brief.end_date, date(2026, 4, 15))

    def test_build_brief_with_missing_fields_raises(self):
        raw_query = "I need a trip to Lisbon."
        with self.assertRaises(ValidationError) as ctx:
            build_brief(raw_query, answers={})

        self.assertIn("missing values", str(ctx.exception).lower())

    def test_validate_brief_payload_rejects_invalid_budget(self):
        payload = {
            "destination": "Seoul",
            "start_date": "2026-05-01",
            "end_date": "2026-05-08",
            "budget_tier": "expensive",
            "group_type": "solo",
            "pace": "moderate",
            "raw_query": "Solo trip to Seoul."
        }

        with self.assertRaises(ValidationError):
            validate_brief_payload(payload)

    def test_validate_brief_payload_accepts_valid_payload(self):
        payload = {
            "destination": "Tokyo",
            "start_date": "2026-10-01",
            "end_date": "2026-10-07",
            "budget_tier": "luxury",
            "group_type": "couple",
            "pace": "relaxed",
            "raw_query": "Couples vacation in Tokyo."
        }

        brief = validate_brief_payload(payload)
        self.assertEqual(brief.destination, "Tokyo")
        self.assertEqual(brief.start_date, date(2026, 10, 1))
        self.assertEqual(brief.end_date, date(2026, 10, 7))
