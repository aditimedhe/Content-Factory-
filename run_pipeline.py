import argparse
import json

from content_factory import run_pipeline_entrypoint


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the end-to-end sprint pipeline for intake, research, writing, and editor review."
    )
    parser.add_argument("query", help="Raw travel query from the user")
    parser.add_argument(
        "--output",
        help="Optional path to save the pipeline run log as JSON",
        default=None,
    )
    parser.add_argument(
        "--html-output",
        help="Optional path to save the compiled self-contained HTML deliverable",
        default=None,
    )
    parser.add_argument(
        "--max-revisions",
        type=int,
        default=3,
        help="Maximum number of editor revision rounds before the pipeline stops.",
    )
    args = parser.parse_args()

    result = run_pipeline_entrypoint(
        args.query,
        output_path=args.output,
        html_output_path=args.html_output,
        max_revisions=args.max_revisions,
    )

    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
