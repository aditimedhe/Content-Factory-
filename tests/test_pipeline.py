import tempfile
import unittest
from pathlib import Path

from content_factory import validate_run_log
from content_factory.pipeline import run_full_pipeline


class TestPipeline(unittest.TestCase):
    def test_run_full_pipeline(self):
        raw_query = "A relaxed family trip to Kyoto from April 10 to April 15 2026 with a mid-tier budget."
        result = run_full_pipeline(raw_query, max_revisions=2)

        self.assertEqual(result["raw_query"], raw_query)
        self.assertIn("pipeline_started_at", result)
        self.assertIn("pipeline_completed_at", result)
        self.assertIn("brief", result)
        self.assertIn("research", result)
        self.assertIn("drafts", result)
        self.assertIn("rounds", result)
        self.assertIn(result["final_status"], {"approved", "failed", "error"})
        self.assertGreaterEqual(len(result["rounds"]), 1)
        self.assertIn("image", result)
        self.assertEqual(result["image"]["image_mime_type"], "image/png")
        self.assertIn("final_html", result)

    def test_run_full_pipeline_saves_html(self):
        raw_query = "A relaxed family trip to Kyoto from April 10 to April 15 2026 with a mid-tier budget."
        with tempfile.TemporaryDirectory() as tmpdir:
            html_path = Path(tmpdir) / "itinerary.html"
            result = run_full_pipeline(raw_query, max_revisions=2, html_output_path=str(html_path))

            self.assertTrue(html_path.exists())
            self.assertIn("html_output_path", result)
            self.assertEqual(result["html_output_path"], str(html_path))
            self.assertGreater(len(result["final_html"]), 0)

    def test_run_full_pipeline_with_no_search_results(self):
        raw_query = "A relaxed family trip to Kyoto from April 10 to April 15 2026 with a mid-tier budget."

        class EmptyProvider:
            def search(self, query: str, num_results: int = 5):
                return []

        result = run_full_pipeline(raw_query, max_revisions=1, search_provider=EmptyProvider())

        self.assertEqual(result["final_status"], "error")
        self.assertIn("pipeline_completed_at", result)
        self.assertTrue(any("research_error" in err for err in result["errors"]))

    def test_run_full_pipeline_failed_critique_loop(self):
        raw_query = "A relaxed family trip to Kyoto from April 10 to April 15 2026 with a mid-tier budget."

        def broken_itinerary_creator(brief, research):
            return type(
                "BrokenItinerary",
                (),
                {
                    "brief": brief,
                    "research": research,
                    "markdown": "No valid day sections here.",
                },
            )()

        result = run_full_pipeline(
            raw_query,
            max_revisions=2,
            itinerary_creator=broken_itinerary_creator,
        )

        self.assertEqual(result["final_status"], "failed")
        self.assertEqual(len(result["rounds"]), 2)
        self.assertEqual(result["errors"], [])

    def test_run_full_pipeline_image_failure(self):
        raw_query = "A relaxed family trip to Kyoto from April 10 to April 15 2026 with a mid-tier budget."

        def broken_image_creator(itinerary):
            raise ValueError("image generation failed")

        result = run_full_pipeline(
            raw_query,
            max_revisions=1,
            image_creator=broken_image_creator,
        )

        self.assertEqual(result["final_status"], "error")
        self.assertTrue(any("image_error" in err for err in result["errors"]))
        self.assertNotIn("final_html", result)

    def test_validate_run_log(self):
        raw_query = "A relaxed family trip to Kyoto from April 10 to April 15 2026 with a mid-tier budget."
        result = run_full_pipeline(raw_query, max_revisions=1)

        # `run_full_pipeline` should produce a valid run log schema.
        validate_run_log(result)
