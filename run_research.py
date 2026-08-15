import argparse
import json
from pathlib import Path

from content_factory import Brief, create_research_artifact, MockSearchProvider


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run Sprint 2 research stage for the travel itinerary pipeline."
    )
    parser.add_argument("brief_json", help="Path to a JSON file containing the validated brief payload")
    parser.add_argument(
        "--num-results",
        type=int,
        default=3,
        help="Number of research results to include in the markdown artifact",
    )
    args = parser.parse_args()

    try:
        brief_payload = load_json_file(args.brief_json)
    except FileNotFoundError:
        print(f"Could not read brief file: {args.brief_json}")
        return
    except json.JSONDecodeError as exc:
        print(f"Invalid JSON in brief file: {exc}")
        return
    except UnicodeDecodeError as exc:
        print(f"Unable to decode brief file: {exc}")
        return

    try:
        brief = Brief.from_dict(brief_payload)
    except Exception as exc:
        print(f"Invalid brief payload: {exc}")
        return

    artifact = create_research_artifact(brief, search_provider=MockSearchProvider(), num_results=args.num_results)

    output = {
        "brief": brief.to_dict(),
        "research_markdown": artifact.markdown,
        "source_urls": artifact.source_urls,
    }
    print(json.dumps(output, indent=2))


def load_json_file(path: str) -> dict:
    raw_bytes = Path(path).read_bytes()
    try:
        return json.loads(raw_bytes.decode("utf-8-sig"))
    except UnicodeDecodeError:
        return json.loads(raw_bytes.decode("utf-16"))


if __name__ == "__main__":
    main()
