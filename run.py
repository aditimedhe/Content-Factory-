import argparse
import json

from content_factory import build_brief, generate_clarifying_questions

FIELD_LABELS = {
    "destination": "destination",
    "travel_dates": "travel dates (e.g. June 5 to June 10 2026)",
    "budget_tier": "budget tier",
    "group_type": "group type",
    "pace": "pace",
}


def prompt_for_answers(fields: list[str]) -> dict[str, str]:
    answers: dict[str, str] = {}
    for field in fields:
        label = FIELD_LABELS.get(field, field)
        answers[field] = input(f"Enter {label}: ").strip()
    return answers


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run Sprint 1 intake builder for the travel itinerary pipeline."
    )
    parser.add_argument("query", help="Raw travel query from the user")
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Ask follow-up questions interactively if the query is incomplete",
    )

    args = parser.parse_args()
    questions = generate_clarifying_questions(args.query)

    if questions and not args.interactive:
        print("Clarifying questions needed:")
        for field, question in questions:
            print(f"- {question}")
        return

    answers: dict[str, str] = {}
    if questions and args.interactive:
        fields = [field for field, _ in questions]
        answers = prompt_for_answers(fields)

    try:
        brief = build_brief(args.query, answers=answers)
    except Exception as exc:
        print(f"Error building brief: {exc}")
        return

    print(json.dumps(brief.to_dict(), indent=2))

if __name__ == "__main__":
    main()
