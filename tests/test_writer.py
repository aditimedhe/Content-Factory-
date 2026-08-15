import unittest
from datetime import date

from content_factory import Brief
from content_factory.research import ResearchArtifact
from content_factory.writer import create_itinerary_markdown


class TestWriter(unittest.TestCase):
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
        self.research = ResearchArtifact(
            brief=self.brief,
            markdown=(
                "- [Current events and openings in Kyoto](https://example.com/kyoto/events): Verified local festivals on the travel dates.\n"
                "- [Top seasonal dining in Kyoto](https://example.com/kyoto/food): Trending restaurants that match a mid-tier budget."
            ),
            source_urls=[
                "https://example.com/kyoto/events",
                "https://example.com/kyoto/food",
            ],
        )

    def test_create_itinerary_markdown(self):
        artifact = create_itinerary_markdown(self.brief, self.research)
        self.assertIn("# Kyoto Travel Itinerary", artifact.markdown)
        self.assertIn("## Day 1", artifact.markdown)
        self.assertIn("family-friendly", artifact.markdown)
        self.assertGreaterEqual(artifact.markdown.count("## Day"), 3)
        self.assertIn("[Current events and openings in Kyoto]", artifact.markdown)

    def test_create_itinerary_markdown_requires_links(self):
        bad_research = ResearchArtifact(
            brief=self.brief,
            markdown="No links here",
            source_urls=[],
        )

        with self.assertRaises(ValueError):
            create_itinerary_markdown(self.brief, bad_research)
