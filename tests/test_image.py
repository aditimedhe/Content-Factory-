import unittest

from content_factory.image import create_image_artifact, generate_scene_prompt
from content_factory.writer import ItineraryArtifact
from content_factory import Brief
from content_factory.research import ResearchArtifact


class TestImage(unittest.TestCase):
    def setUp(self) -> None:
        self.brief = Brief(
            destination="Kyoto",
            start_date="2026-04-10",
            end_date="2026-04-15",
            budget_tier="mid-tier",
            group_type="family",
            pace="relaxed",
            raw_query="A relaxed family trip to Kyoto from April 10 to April 15 2026 with a mid-tier budget.",
        )
        self.research = ResearchArtifact(
            brief=self.brief,
            markdown=(
                "- [Current events and openings in Kyoto](https://example.com/kyoto/events): Verified local festivals.\n"
                "- [Top seasonal dining in Kyoto](https://example.com/kyoto/food): Trending restaurants."
            ),
            source_urls=[
                "https://example.com/kyoto/events",
                "https://example.com/kyoto/food",
            ],
        )
        self.itinerary = ItineraryArtifact(
            brief=self.brief,
            research=self.research,
            markdown=(
                "# Kyoto Travel Itinerary\n\n"
                "## Day 1: Friday, April 10, 2026\n\n"
                "- [Current events and openings in Kyoto](https://example.com/kyoto/events): Verified local festivals."
            ),
        )

    def test_generate_scene_prompt(self):
        prompt = generate_scene_prompt(self.itinerary.markdown)
        self.assertIsInstance(prompt, str)
        self.assertTrue(len(prompt) > 0)

    def test_create_image_artifact(self):
        artifact = create_image_artifact(self.itinerary)
        self.assertIn("image_prompt", artifact)
        self.assertIn("image_base64", artifact)
        self.assertEqual(artifact["image_mime_type"], "image/png")
        self.assertTrue(artifact["image_base64"].startswith("iVBOR"))
