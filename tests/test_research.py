import unittest
from datetime import date

from content_factory import Brief
from content_factory.research import (
    MockSearchProvider,
    build_research_query,
    create_research_artifact,
)


class TestResearch(unittest.TestCase):
    def setUp(self) -> None:
        self.brief = Brief(
            destination="Lisbon",
            start_date=date(2026, 6, 1),
            end_date=date(2026, 6, 5),
            budget_tier="mid-tier",
            group_type="couple",
            pace="relaxed",
            raw_query="A relaxed couple trip to Lisbon from June 1 to June 5 2026 with a mid-tier budget.",
        )

    def test_build_research_query(self):
        query = build_research_query(self.brief)
        self.assertIn("Lisbon", query)
        self.assertIn("2026-06-01", query)
        self.assertIn("mid-tier", query)

    def test_create_research_artifact_with_mock_provider(self):
        artifact = create_research_artifact(self.brief, search_provider=MockSearchProvider(), num_results=2)
        self.assertIsInstance(artifact.markdown, str)
        self.assertEqual(len(artifact.source_urls), 2)
        self.assertIn("lisbon", artifact.source_urls[0].lower())
        self.assertTrue(artifact.markdown.startswith("- ["))

    def test_create_research_artifact_raises_when_no_results(self):
        class EmptyProvider:
            def search(self, query: str, num_results: int = 5):
                return []

        with self.assertRaises(ValueError):
            create_research_artifact(self.brief, search_provider=EmptyProvider())
