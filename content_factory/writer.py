import re
from dataclasses import dataclass
from datetime import timedelta
from typing import List

from .research import ResearchArtifact
from .schemas import Brief

LINK_PATTERN = re.compile(r"\[([^\]]+)\]\(([^\)]+)\)")


@dataclass
class ItineraryArtifact:
    brief: Brief
    research: ResearchArtifact
    markdown: str


def _extract_research_links(markdown: str) -> list[tuple[str, str]]:
    return LINK_PATTERN.findall(markdown)


def _describe_budget_tier(budget_tier: str) -> str:
    tier = budget_tier.strip().lower()
    if tier == "backpacker":
        return "budget-friendly"
    if tier == "luxury":
        return "luxurious"
    return "comfortable"


def _describe_pace(pace: str) -> str:
    pace = pace.strip().lower()
    if pace in {"relaxed", "leisurely"}:
        return "easygoing"
    if pace in {"active", "fast-paced", "packed"}:
        return "energetic"
    return "balanced"


def _describe_group(group_type: str) -> str:
    group_type = group_type.strip().lower()
    if group_type == "solo":
        return "solo traveler"
    if group_type == "couple":
        return "couple"
    if group_type == "family":
        return "family"
    return group_type


def _format_date(date_obj) -> str:
    return date_obj.strftime("%A, %B %d, %Y")


def create_itinerary_markdown(brief: Brief, research: ResearchArtifact) -> ItineraryArtifact:
    links = _extract_research_links(research.markdown)
    if len(links) < 1:
        raise ValueError("Research markdown must include at least one inline hyperlink")

    intro = [
        f"# {brief.destination} Travel Itinerary",
        "",
        f"A {_describe_pace(brief.pace)}, {_describe_budget_tier(brief.budget_tier)} itinerary for a {_describe_group(brief.group_type)}.",
        f"This itinerary is grounded in current local research for {brief.destination} from {brief.start_date.isoformat()} to {brief.end_date.isoformat()}.",
        "",
        "---",
        "",
    ]

    days: List[str] = []
    current_date = brief.start_date
    day_index = 1
    while current_date <= brief.end_date:
        title = f"## Day {day_index}: {_format_date(current_date)}"
        lines = [title, ""]
        research_link = links[(day_index - 1) % len(links)]
        anchor_text, url = research_link

        if day_index == 1:
            lines.append(
                f"- Arrive in {brief.destination} and settle into your accommodations. Then explore {anchor_text} "
                f"for a sense of current local happenings and openings: [{anchor_text}]({url})."
            )
            lines.append(
                "- Spend the afternoon sampling highly recommended local eateries and markets that match your budget and group style."
            )
        else:
            lines.append(
                f"- Begin the day with a relaxed visit guided by {anchor_text}: [{anchor_text}]({url})."
            )
            lines.append(
                "- Balance sightseeing with downtime so the pace stays enjoyable through the whole trip."
            )

        if brief.group_type.strip().lower() == "family":
            lines.append("- Choose activities that are easy to enjoy together, with plenty of breaks for children and family-friendly dining.")
        elif brief.group_type.strip().lower() == "couple":
            lines.append("- Include at least one memorable meal or scenic moment for two.")
        elif brief.group_type.strip().lower() == "solo":
            lines.append("- Keep the day flexible so you can explore independently and linger where you want.")

        lines.append("")
        days.extend(lines)
        current_date += timedelta(days=1)
        day_index += 1

    markdown = "\n".join(intro + days).strip()
    return ItineraryArtifact(brief=brief, research=research, markdown=markdown)
