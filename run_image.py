import argparse
import json
from pathlib import Path

from content_factory import Brief, ResearchArtifact, ItineraryArtifact, create_image_artifact


def load_json_file(path: str) -> dict:
    raw_bytes = Path(path).read_bytes()
    try:
        return json.loads(raw_bytes.decode("utf-8-sig"))
    except UnicodeDecodeError:
        return json.loads(raw_bytes.decode("utf-16"))


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run Sprint 5 image artifact generation for the travel itinerary pipeline."
    )
    parser.add_argument("brief_json", help="Path to a JSON file containing the validated brief payload")
    parser.add_argument("research_json", help="Path to a JSON file containing the research artifact")
    parser.add_argument("output", help="Path to save the image artifact JSON", default="image_artifact.json")
    args = parser.parse_args()

    brief_payload = load_json_file(args.brief_json)
    research_payload = load_json_file(args.research_json)

    brief = Brief.from_dict(brief_payload)
    research = ResearchArtifact(
        brief=brief,
        markdown=research_payload["research_markdown"],
        source_urls=research_payload["source_urls"],
    )
    itinerary = ItineraryArtifact(
        brief=brief,
        research=research,
        markdown=research_payload.get("draft_markdown", ""),
    )

    image_artifact = create_image_artifact(itinerary)
    with open(args.output, "w", encoding="utf-8") as handle:
        json.dump(image_artifact, handle, indent=2, ensure_ascii=False)
    print(f"Saved image artifact to {args.output}")


if __name__ == "__main__":
    main()
