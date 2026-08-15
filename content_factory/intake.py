import re
from datetime import date
from typing import Any

from .schemas import Brief, ValidationError

MONTH_NAMES = {
    "january": 1,
    "february": 2,
    "march": 3,
    "april": 4,
    "may": 5,
    "june": 6,
    "july": 7,
    "august": 8,
    "september": 9,
    "sept": 9,
    "october": 10,
    "november": 11,
    "december": 12,
}

Q_ORDER = ["destination", "travel_dates", "budget_tier", "group_type", "pace"]
CLARIFYING_QUESTIONS = {
    "destination": "What destination would you like to visit?",
    "travel_dates": "What travel dates or trip window do you have in mind?",
    "budget_tier": "What budget tier are you aiming for? (backpacker, mid-tier, or luxury)",
    "group_type": "Who are you traveling with? (solo, couple, family, or friends)",
    "pace": "What pace do you prefer? (relaxed, moderate, or active)",
}

BUDGET_KEYWORDS = {
    "backpacker": "backpacker",
    "budget": "backpacker",
    "mid-tier": "mid-tier",
    "mid tier": "mid-tier",
    "midtier": "mid-tier",
    "luxury": "luxury",
    "premium": "luxury",
}

GROUP_KEYWORDS = {
    "solo": "solo",
    "couple": "couple",
    "family": "family",
    "friends": "friends",
    "group": "group",
}

PACE_KEYWORDS = {
    "relaxed": "relaxed",
    "relaxing": "relaxed",
    "leisurely": "relaxed",
    "moderate": "moderate",
    "active": "active",
    "fast-paced": "active",
    "packed": "active",
}

DATE_RANGE_PATTERNS = [
    re.compile(
        r"\bfrom\s+([A-Za-z]+)\s+(\d{1,2})(?:st|nd|rd|th)?(?:,?\s*(\d{4}))?\s+to\s+([A-Za-z]+)\s+(\d{1,2})(?:st|nd|rd|th)?(?:,?\s*(\d{4}))?\b",
        flags=re.IGNORECASE,
    ),
    re.compile(
        r"\b([A-Za-z]+)\s+(\d{1,2})(?:st|nd|rd|th)?\s*(?:-|to)\s*(\d{1,2})(?:st|nd|rd|th)?(?:,?\s*(\d{4}))?\b",
        flags=re.IGNORECASE,
    ),
    re.compile(
        r"\b(\d{1,2})(?:st|nd|rd|th)?\s+([A-Za-z]+)\s*(?:-|to)\s*(\d{1,2})(?:st|nd|rd|th)?(?:,?\s*(\d{4}))?\b",
        flags=re.IGNORECASE,
    ),
]

DESTINATION_PATTERNS = [
    re.compile(r"\bto\s+([A-Z][A-Za-z\s]+?)(?:\?|\.|,|\band\b|\bwith\b|\bfrom\b|$)", flags=re.IGNORECASE),
    re.compile(r"\bin\s+([A-Z][A-Za-z\s]+?)(?:\?|\.|,|\band\b|\bwith\b|\bfrom\b|$)", flags=re.IGNORECASE),
    re.compile(r"\bat\s+([A-Z][A-Za-z\s]+?)(?:\?|\.|,|\band\b|\bwith\b|\bfrom\b|$)", flags=re.IGNORECASE),
]


def _normalize_text(value: str) -> str:
    return value.strip().replace("\n", " ").lower()


def _first_non_empty(*values: str) -> str | None:
    for value in values:
        if value and value.strip():
            return value.strip()
    return None


def _parse_simple_date(month_name: str, day: int, year: int | None = None) -> date:
    month_num = MONTH_NAMES.get(month_name.lower())
    if not month_num:
        raise ValueError(f"Unknown month name: {month_name}")

    if year is None:
        year = date.today().year
    return date(year=year, month=month_num, day=day)


def _parse_date_range(text: str) -> tuple[date, date] | None:
    for pattern in DATE_RANGE_PATTERNS:
        match = pattern.search(text)
        if not match:
            continue

        groups = match.groups()
        if len(groups) == 6:
            month1, day1, year1, month2, day2, year2 = groups
            year1 = year1 or year2 or str(date.today().year)
            year2 = year2 or year1
            return (
                _parse_simple_date(month1, int(day1), int(year1)),
                _parse_simple_date(month2, int(day2), int(year2)),
            )

        if len(groups) == 4:
            part1, part2, part3, year = groups
            if part1.isdigit():
                day1, month1, day2 = int(part1), part2, int(part3)
                year1 = int(year) if year else date.today().year
                return (
                    _parse_simple_date(month1, day1, year1),
                    _parse_simple_date(month1, day2, year1),
                )
            if part2.isdigit():
                month1, day1, day2 = part1, int(part2), int(part3)
                year1 = int(year) if year else date.today().year
                return (
                    _parse_simple_date(month1, day1, year1),
                    _parse_simple_date(month1, day2, year1),
                )

    return None


def _extract_destination(raw_query: str) -> str | None:
    for pattern in DESTINATION_PATTERNS:
        match = pattern.search(raw_query)
        if match:
            destination = match.group(1).strip().rstrip(".",)
            return destination
    return None


def _extract_budget_tier(raw_query: str) -> str | None:
    normalized = _normalize_text(raw_query)
    for token in sorted(BUDGET_KEYWORDS, key=lambda value: -len(value)):
        if re.search(rf"\b{re.escape(token)}\b", normalized):
            return BUDGET_KEYWORDS[token]
    return None


def _extract_group_type(raw_query: str) -> str | None:
    normalized = _normalize_text(raw_query)
    for token in sorted(GROUP_KEYWORDS, key=lambda value: -len(value)):
        if re.search(rf"\b{re.escape(token)}\b", normalized):
            return GROUP_KEYWORDS[token]
    return None


def _extract_pace(raw_query: str) -> str | None:
    normalized = _normalize_text(raw_query)
    for token, normalized_value in PACE_KEYWORDS.items():
        if token in normalized:
            return normalized_value
    return None


def _extract_dates(raw_query: str) -> tuple[date | None, date | None]:
    parsed = _parse_date_range(raw_query)
    if parsed:
        return parsed

    return None, None


def _coerce_date_value(value: Any) -> date | None:
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        parsed = _parse_date_range(value)
        if parsed:
            return parsed[0]
        try:
            return date.fromisoformat(value)
        except ValueError:
            return None
    return None


def _coerce_travel_dates(value: Any) -> tuple[date | None, date | None]:
    if isinstance(value, str):
        parsed = _parse_date_range(value)
        if parsed:
            return parsed
        return None, None
    if isinstance(value, dict):
        return _coerce_date_value(value.get("start_date")), _coerce_date_value(value.get("end_date"))
    return None, None


def _build_candidate_fields(raw_query: str, answers: dict[str, Any] | None = None) -> dict[str, Any]:
    answers = answers or {}
    destination = _first_non_empty(
        answers.get("destination"),
        _extract_destination(raw_query),
    )
    budget_tier = _first_non_empty(
        answers.get("budget_tier"),
        _extract_budget_tier(raw_query),
    )
    group_type = _first_non_empty(
        answers.get("group_type"),
        _extract_group_type(raw_query),
    )
    pace = _first_non_empty(
        answers.get("pace"),
        _extract_pace(raw_query),
    )

    start_date = None
    end_date = None
    date_answer = answers.get("travel_dates")
    if date_answer is not None:
        start_date, end_date = _coerce_travel_dates(date_answer)
    else:
        start_date = _coerce_date_value(answers.get("start_date"))
        end_date = _coerce_date_value(answers.get("end_date"))

    if start_date is None or end_date is None:
        extracted_start, extracted_end = _extract_dates(raw_query)
        start_date = start_date or extracted_start
        end_date = end_date or extracted_end

    return {
        "destination": destination,
        "start_date": start_date,
        "end_date": end_date,
        "budget_tier": budget_tier,
        "group_type": group_type,
        "pace": pace,
    }


def generate_clarifying_questions(raw_query: str, max_questions: int = 3) -> list[tuple[str, str]]:
    candidate_fields = _build_candidate_fields(raw_query)
    missing = []
    if not candidate_fields["destination"]:
        missing.append("destination")
    if not (candidate_fields["start_date"] and candidate_fields["end_date"]):
        missing.append("travel_dates")
    if not candidate_fields["budget_tier"]:
        missing.append("budget_tier")
    if not candidate_fields["group_type"]:
        missing.append("group_type")
    if not candidate_fields["pace"]:
        missing.append("pace")

    return [
        (field, CLARIFYING_QUESTIONS[field])
        for field in Q_ORDER
        if field in missing
    ][:max_questions]


def build_brief(raw_query: str, answers: dict[str, Any]) -> Brief:
    if answers is None:
        raise ValidationError("answers must be provided to build a brief")

    candidate_fields = _build_candidate_fields(raw_query, answers)
    missing_fields = [
        field for field, value in candidate_fields.items()
        if value is None
    ]
    if missing_fields:
        raise ValidationError(
            f"Cannot build brief; missing values for: {missing_fields}"
        )

    return Brief(
        destination=candidate_fields["destination"],
        start_date=candidate_fields["start_date"],
        end_date=candidate_fields["end_date"],
        budget_tier=candidate_fields["budget_tier"],
        group_type=candidate_fields["group_type"],
        pace=candidate_fields["pace"],
        raw_query=raw_query,
    )


def validate_brief_payload(payload: dict[str, Any]) -> Brief:
    try:
        return Brief.from_dict(payload)
    except ValidationError as exc:
        raise
    except Exception as exc:
        raise ValidationError(str(exc)) from exc
