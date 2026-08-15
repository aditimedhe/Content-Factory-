from dataclasses import dataclass
from typing import Protocol

from .schemas import Brief


@dataclass
class ResearchResult:
    title: str
    url: str
    snippet: str

    def to_markdown(self) -> str:
        return f"- [{self.title}]({self.url}): {self.snippet}"


@dataclass
class ResearchArtifact:
    brief: Brief
    markdown: str
    source_urls: list[str]


class SearchProvider(Protocol):
    def search(self, query: str, num_results: int = 5) -> list[ResearchResult]:
        ...


class MockSearchProvider:
    def search(self, query: str, num_results: int = 5) -> list[ResearchResult]:
        destination = "your destination"
        if query:
            destination = query.split(" in ")[-1].split(" for ")[0].strip()

        results = [
            ResearchResult(
                title=f"Current events and openings in {destination}",
                url=f"https://www.example.com/{destination.replace(' ', '-').lower()}/events",
                snippet="Verified local festivals, museum hours, and temporary closures for the requested travel window.",
            ),
            ResearchResult(
                title=f"Top seasonal dining and food markets in {destination}",
                url=f"https://www.example.com/{destination.replace(' ', '-').lower()}/food-guide",
                snippet="Trending restaurants, cafes, and food markets that match the requested budget and group style.",
            ),
            ResearchResult(
                title=f"Latest travel advisory and neighborhood tips for {destination}",
                url=f"https://www.example.com/{destination.replace(' ', '-').lower()}/travel-advice",
                snippet="Current practical advice for transit, weather, and pace-based sightseeing routes.",
            ),
        ]
        return results[:num_results]


def build_research_query(brief: Brief) -> str:
    return (
        f"current travel news and local events in {brief.destination} "
        f"for dates {brief.start_date.isoformat()} to {brief.end_date.isoformat()} "
        f"for a {brief.budget_tier} {brief.group_type} trip at a {brief.pace} pace"
    )


def create_research_artifact(
    brief: Brief,
    search_provider: SearchProvider | None = None,
    num_results: int = 3,
) -> ResearchArtifact:
    provider = search_provider or MockSearchProvider()
    query = build_research_query(brief)
    results = provider.search(query, num_results=num_results)
    if not results:
        raise ValueError("No research results were returned from the provider")

    markdown = "\n".join(result.to_markdown() for result in results)
    source_urls = [result.url for result in results]
    return ResearchArtifact(brief=brief, markdown=markdown, source_urls=source_urls)
