import re
from dataclasses import dataclass
from typing import List

from .schemas import Brief

LINK_PATTERN = re.compile(r"\[([^\]]+)\]\(([^\)]+)\)")
DAY_HEADER_PATTERN = re.compile(r"^##\s+Day\s+\d+:", flags=re.MULTILINE)
BULLET_PATTERN = re.compile(r"^\s*-\s+", flags=re.MULTILINE)


@dataclass
class EditorVerdict:
    approved: bool
    feedback: str


def _extract_links(markdown: str) -> List[tuple[str, str]]:
    return LINK_PATTERN.findall(markdown)


def _count_days(markdown: str) -> int:
    return len(DAY_HEADER_PATTERN.findall(markdown))


def _count_bullets(markdown: str) -> int:
    return len(BULLET_PATTERN.findall(markdown))


def _extract_day_blocks(markdown: str) -> List[str]:
    positions = [m.start() for m in DAY_HEADER_PATTERN.finditer(markdown)]
    if not positions:
        return []
    blocks = []
    for index, start in enumerate(positions):
        end = positions[index + 1] if index + 1 < len(positions) else len(markdown)
        blocks.append(markdown[start:end].strip())
    return blocks


def _check_budget(brief: Brief, markdown: str) -> bool:
    budget = brief.budget_tier.strip().lower()
    low_terms = ["budget", "economy", "affordable", "backpacker"]
    luxury_terms = ["luxury", "luxurious", "premium", "fine dining", "spa"]

    if budget == "luxury":
        return not any(term in markdown.lower() for term in low_terms)
    if budget in {"backpacker", "mid-tier", "mid tier", "midtier"}:
        return not any(term in markdown.lower() for term in luxury_terms)
    return True


def _check_pace(brief: Brief, markdown: str) -> bool:
    pace = brief.pace.strip().lower()
    text = markdown.lower()
    if pace in {"relaxed", "leisurely"}:
        return any(word in text for word in ["relaxed", "downtime", "easygoing", "balance", "balanced"])
    if pace in {"active", "fast-paced", "packed"}:
        return any(word in text for word in ["energetic", "active", "packed", "busy"])
    if pace == "moderate":
        return any(word in text for word in ["balanced", "easygoing", "energetic", "relaxed"])
    return True


def _check_geography(markdown: str) -> bool:
    day_blocks = _extract_day_blocks(markdown)
    if not day_blocks:
        return False
    for block in day_blocks:
        bullets = BULLET_PATTERN.findall(block)
        if len(bullets) > 5:
            return False
    return True


def _check_links(markdown: str) -> bool:
    return len(_extract_links(markdown)) >= 3


def validate_itinerary(brief: Brief, itinerary_markdown: str) -> EditorVerdict:
    issues: List[str] = []

    if _count_days(itinerary_markdown) != (brief.end_date - brief.start_date).days + 1:
        issues.append("The itinerary must include one day section per travel date.")

    if not _check_links(itinerary_markdown):
        issues.append("The itinerary must contain at least 3 inline hyperlinks.")

    if not _check_budget(brief, itinerary_markdown):
        issues.append("The itinerary does not match the requested budget tier.")

    if not _check_pace(brief, itinerary_markdown):
        issues.append("The itinerary does not reflect the requested pace.")

    if not _check_geography(itinerary_markdown):
        issues.append("One or more daily plans appear too busy or unrealistic for a single day.")

    if issues:
        return EditorVerdict(approved=False, feedback="; ".join(issues))
    return EditorVerdict(approved=True, feedback="Approved")
