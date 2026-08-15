import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from .editor import EditorVerdict, validate_itinerary
from .html import compile_itinerary_html, save_html_file
from .image import create_image_artifact
from .intake import build_brief, generate_clarifying_questions
from .research import (
    MockSearchProvider,
    ResearchArtifact,
    SearchProvider,
    create_research_artifact,
)
from .schemas import Brief, ValidationError
from .writer import ItineraryArtifact, create_itinerary_markdown


class PipelineError(Exception):
    pass


def load_json_file(path: str) -> dict[str, Any]:
    raw_bytes = Path(path).read_bytes()
    try:
        return json.loads(raw_bytes.decode("utf-8-sig"))
    except UnicodeDecodeError:
        return json.loads(raw_bytes.decode("utf-16"))


def save_json_file(path: str, payload: dict[str, Any]) -> None:
    Path(path).write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def _utc_timestamp() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _validate_brief(brief: Brief) -> None:
    if not isinstance(brief, Brief):
        raise PipelineError("Brief output is not a Brief instance")
    if brief.start_date > brief.end_date:
        raise PipelineError("Brief has invalid date range")


def _validate_research_artifact(artifact: ResearchArtifact) -> None:
    if not artifact.markdown or not artifact.source_urls:
        raise PipelineError("Research artifact must include markdown and source URLs")


def _validate_itinerary_artifact(itinerary: ItineraryArtifact) -> None:
    if not itinerary.markdown:
        raise PipelineError("Itinerary artifact must include markdown")
    if itinerary.markdown.count("## Day") == 0:
        raise PipelineError("Itinerary markdown must include day sections")


def _validate_image_artifact(image_artifact: dict[str, str]) -> None:
    if not image_artifact.get("image_base64"):
        raise PipelineError("Image artifact must contain Base64 image data")
    if not image_artifact.get("image_mime_type"):
        raise PipelineError("Image artifact must contain a MIME type")


def _validate_html(html: str) -> None:
    if not html.strip().startswith("<!DOCTYPE html>"):
        raise PipelineError("Compiled HTML must begin with a valid document type")


def _run_editor_review_loop(
    brief: Brief,
    research_artifact: ResearchArtifact,
    max_revisions: int,
    itinerary_creator: Callable[[Brief, ResearchArtifact], ItineraryArtifact],
) -> tuple[ItineraryArtifact, list[str], list[dict[str, Any]], str]:
    drafts: list[str] = []
    rounds: list[dict[str, Any]] = []
    draft = itinerary_creator(brief, research_artifact)
    drafts.append(draft.markdown)
    final_status = "failed"

    for round_index in range(1, max_revisions + 1):
        verdict = validate_itinerary(brief, draft.markdown)
        round_entry = {
            "round": round_index,
            "approved": verdict.approved,
            "feedback": verdict.feedback,
            "itinerary": draft.markdown,
        }
        rounds.append(round_entry)

        if verdict.approved:
            final_status = "approved"
            break

        if round_index == max_revisions:
            final_status = "failed"
            break

        draft = itinerary_creator(brief, research_artifact)
        drafts.append(draft.markdown)

    return draft, drafts, rounds, final_status


def run_full_pipeline(
    raw_query: str,
    max_revisions: int = 3,
    html_output_path: str | None = None,
    search_provider: SearchProvider | None = None,
    itinerary_creator: Callable[[Brief, ResearchArtifact], ItineraryArtifact] | None = None,
    image_creator: Callable[[ItineraryArtifact], dict[str, str]] | None = None,
) -> dict[str, Any]:
    run_log: dict[str, Any] = {
        "raw_query": raw_query,
        "pipeline_started_at": _utc_timestamp(),
        "rounds": [],
        "final_status": None,
        "errors": [],
        "max_revisions": max_revisions,
    }

    try:
        brief = build_brief(raw_query, answers={})
        _validate_brief(brief)
        run_log["brief"] = brief.to_dict()
    except Exception as exc:
        run_log["final_status"] = "error"
        run_log["errors"].append(f"brief_error: {exc}")
        run_log["pipeline_completed_at"] = _utc_timestamp()
        return run_log

    try:
        provider = search_provider or MockSearchProvider()
        research_artifact = create_research_artifact(
            brief, search_provider=provider, num_results=3
        )
        _validate_research_artifact(research_artifact)
        run_log["research"] = {
            "markdown": research_artifact.markdown,
            "source_urls": research_artifact.source_urls,
        }
    except Exception as exc:
        run_log["final_status"] = "error"
        run_log["errors"].append(f"research_error: {exc}")
        run_log["pipeline_completed_at"] = _utc_timestamp()
        return run_log

    try:
        creator = itinerary_creator or create_itinerary_markdown
        itinerary_artifact, drafts, rounds, final_status = _run_editor_review_loop(
            brief,
            research_artifact,
            max_revisions,
            creator,
        )
        run_log["drafts"] = drafts
        run_log["rounds"] = rounds
        run_log["final_status"] = final_status
        run_log["final_itinerary"] = itinerary_artifact.markdown
    except Exception as exc:
        run_log["final_status"] = "error"
        run_log["errors"].append(f"editor_error: {exc}")
        run_log["pipeline_completed_at"] = _utc_timestamp()
        return run_log

    if run_log["final_status"] == "failed":
        run_log["pipeline_completed_at"] = _utc_timestamp()
        return run_log

    try:
        _validate_itinerary_artifact(itinerary_artifact)
    except Exception as exc:
        run_log["final_status"] = "error"
        run_log["errors"].append(f"itinerary_validation_error: {exc}")
        run_log["pipeline_completed_at"] = _utc_timestamp()
        return run_log

    try:
        image_creator_fn = image_creator or create_image_artifact
        image_artifact = image_creator_fn(itinerary_artifact)
        _validate_image_artifact(image_artifact)
        run_log["image"] = image_artifact
    except Exception as exc:
        run_log["final_status"] = "error"
        run_log["errors"].append(f"image_error: {exc}")
        run_log["pipeline_completed_at"] = _utc_timestamp()
        return run_log

    try:
        final_html = compile_itinerary_html(itinerary_artifact, image_artifact)
        _validate_html(final_html)
        run_log["final_html"] = final_html
        if html_output_path:
            save_html_file(html_output_path, final_html)
            run_log["html_output_path"] = html_output_path
    except Exception as exc:
        run_log["final_status"] = "error"
        run_log["errors"].append(f"html_error: {exc}")
        run_log["pipeline_completed_at"] = _utc_timestamp()
        return run_log

    run_log["pipeline_completed_at"] = _utc_timestamp()
    return run_log


def run_pipeline_entrypoint(
    raw_query: str,
    output_path: str | None = None,
    html_output_path: str | None = None,
    max_revisions: int = 3,
) -> dict[str, Any]:
    result = run_full_pipeline(raw_query, max_revisions=max_revisions, html_output_path=html_output_path)
    if output_path:
        save_json_file(output_path, result)
    return result
