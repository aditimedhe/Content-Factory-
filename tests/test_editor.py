import unittest
from datetime import date

from content_factory import Brief
from content_factory.editor import validate_itinerary


class TestEditor(unittest.TestCase):
    def setUp(self) -> None:
        self.brief = Brief(
            destination="Kyoto",
            start_date=date(2026, 4, 10),
            end_date=date(2026, 4, 12),
            budget_tier="mid-tier",
            group_type="family",
            pace="relaxed",
            raw_query="A relaxed family trip to Kyoto from April 10 to April 12 2026 with a mid-tier budget.",
        )

    def test_validate_itinerary_approves_good_itinerary(self):
        markdown = (
            "## Day 1: Friday, April 10, 2026\n\n"
            "- [Current events and openings in Kyoto](https://example.com/kyoto/events): Verified local festivals.\n"
            "- Take it easy with a relaxed morning and balance the afternoon with light sightseeing.\n"
            "## Day 2: Saturday, April 11, 2026\n\n"
            "- [Top seasonal dining in Kyoto](https://example.com/kyoto/food): Trending restaurants.\n"
            "- Keep the day easygoing with breaks and local markets.\n"
            "## Day 3: Sunday, April 12, 2026\n\n"
            "- [Latest travel advisory and neighborhood tips](https://example.com/kyoto/travel-advice): Practical advice.\n"
            "- Enjoy balanced exploration with downtime.\n"
        )
        verdict = validate_itinerary(self.brief, markdown)
        self.assertTrue(verdict.approved)
        self.assertEqual(verdict.feedback, "Approved")

    def test_validate_itinerary_rejects_missing_days(self):
        markdown = (
            "## Day 1: Friday, April 10, 2026\n\n"
            "- [Current events and openings in Kyoto](https://example.com/kyoto/events): Verified local festivals.\n"
            "- Take it easy with a relaxed morning and balance the afternoon with light sightseeing.\n"
        )
        verdict = validate_itinerary(self.brief, markdown)
        self.assertFalse(verdict.approved)
        self.assertIn("one day section per travel date", verdict.feedback.lower())

    def test_validate_itinerary_rejects_missing_links(self):
        markdown = (
            "## Day 1: Friday, April 10, 2026\n\n"
            "- Visit the city center and relax by the river.\n"
            "## Day 2: Saturday, April 11, 2026\n\n"
            "- Explore the markets and enjoy easygoing sightseeing.\n"
            "## Day 3: Sunday, April 12, 2026\n\n"
            "- Finish with a balanced day of culture and downtime.\n"
        )
        verdict = validate_itinerary(self.brief, markdown)
        self.assertFalse(verdict.approved)
        self.assertIn("inline hyperlinks", verdict.feedback.lower())
