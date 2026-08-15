import argparse
import json
from pathlib import Path

from content_factory import Brief, ResearchArtifact, create_itinerary_markdown


def load_json_file(path: str) -> dict:
    raw_bytes = Path(path).read_bytes()
    try:
        return json.loads(raw_bytes.decode("utf-8-sig"))
    except UnicodeDecodeError:
        return json.loads(raw_bytes.decode("utf-16"))


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run Sprint 3 itinerary writer for the travel itinerary pipeline."
    )
    parser.add_argument("brief_json", help="Path to a JSON file containing the validated brief payload")
    parser.add_argument("research_json", help="Path to a JSON file containing the research artifact")
    args = parser.parse_args()

    try:
        brief_payload = load_json_file(args.brief_json)
    except FileNotFoundError:
        print(f"Could not read brief file: {args.brief_json}")
        return
    except json.JSONDecodeError as exc:
        print(f"Invalid JSON in brief file: {exc}")
        return

    try:
        research_payload = load_json_file(args.research_json)
    except FileNotFoundError:
        print(f"Could not read research file: {args.research_json}")
        return
    except json.JSONDecodeError as exc:
        print(f"Invalid JSON in research file: {exc}")
        return

    try:
        brief = Brief.from_dict(brief_payload)
    except Exception as exc:
        print(f"Invalid brief payload: {exc}")
        return

    try:
        research = ResearchArtifact(
            brief=brief,
            markdown=research_payload["research_markdown"],
            source_urls=research_payload["source_urls"],
        )
    except KeyError as exc:
        print(f"Invalid research payload; missing key: {exc}")
        return

    try:
        itinerary = create_itinerary_markdown(brief, research)
    except Exception as exc:
        print(f"Failed to create itinerary: {exc}")
        return

    print(itinerary.markdown)


if __name__ == "__main__":
    main()
