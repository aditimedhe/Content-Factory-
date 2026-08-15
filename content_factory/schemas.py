from dataclasses import dataclass
from datetime import date, datetime
from typing import Any

class ValidationError(ValueError):
    pass

ALLOWED_BUDGET_TIERS = {"backpacker", "mid-tier", "mid tier", "midtier", "luxury"}
ALLOWED_GROUP_TYPES = {"solo", "couple", "family", "friends", "group"}
ALLOWED_PACES = {"relaxed", "moderate", "active", "leisurely", "fast-paced", "packed"}

RUN_LOG_FINAL_STATUSES = {"approved", "failed", "error"}


def _parse_iso_timestamp(value: str) -> datetime:
    if value.endswith("Z"):
        value = value[:-1] + "+00:00"
    return datetime.fromisoformat(value)


def validate_run_log(payload: dict[str, Any]) -> None:
    required = [
        "raw_query",
        "pipeline_started_at",
        "pipeline_completed_at",
        "rounds",
        "final_status",
        "errors",
        "max_revisions",
    ]
    missing = [key for key in required if key not in payload]
    if missing:
        raise ValidationError(f"Missing run log fields: {missing}")

    try:
        _parse_iso_timestamp(payload["pipeline_started_at"])
        _parse_iso_timestamp(payload["pipeline_completed_at"])
    except Exception as exc:
        raise ValidationError(f"Invalid timestamp format in run log: {exc}") from exc

    final_status = payload["final_status"]
    if final_status not in RUN_LOG_FINAL_STATUSES:
        raise ValidationError(
            f"final_status must be one of {sorted(RUN_LOG_FINAL_STATUSES)}"
        )

    if not isinstance(payload["rounds"], list):
        raise ValidationError("rounds must be a list")
    if not isinstance(payload["errors"], list):
        raise ValidationError("errors must be a list")
    if not isinstance(payload["max_revisions"], int):
        raise ValidationError("max_revisions must be an integer")

    if payload["errors"] and final_status != "error":
        raise ValidationError("final_status must be 'error' when errors are present")

    if final_status == "error" and not payload["errors"]:
        raise ValidationError("errors must be populated when final_status is 'error'")

@dataclass
class Brief:
    destination: str
    start_date: date
    end_date: date
    budget_tier: str
    group_type: str
    pace: str
    raw_query: str

    def __post_init__(self) -> None:
        if not self.destination or not self.destination.strip():
            raise ValidationError("destination is required")

        if self.start_date > self.end_date:
            raise ValidationError("start_date must be on or before end_date")

        normalized_budget = self.budget_tier.strip().lower()
        if normalized_budget not in ALLOWED_BUDGET_TIERS:
            raise ValidationError(
                f"budget_tier must be one of {sorted(ALLOWED_BUDGET_TIERS)}"
            )

        normalized_group = self.group_type.strip().lower()
        if normalized_group not in ALLOWED_GROUP_TYPES:
            raise ValidationError(
                f"group_type must be one of {sorted(ALLOWED_GROUP_TYPES)}"
            )

        normalized_pace = self.pace.strip().lower()
        if normalized_pace not in ALLOWED_PACES:
            raise ValidationError(
                f"pace must be one of {sorted(ALLOWED_PACES)}"
            )

    def to_dict(self) -> dict[str, Any]:
        return {
            "destination": self.destination,
            "start_date": self.start_date.isoformat(),
            "end_date": self.end_date.isoformat(),
            "budget_tier": self.budget_tier,
            "group_type": self.group_type,
            "pace": self.pace,
            "raw_query": self.raw_query,
        }

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "Brief":
        missing = [field for field in [
            "destination",
            "start_date",
            "end_date",
            "budget_tier",
            "group_type",
            "pace",
            "raw_query",
        ] if field not in payload]
        if missing:
            raise ValidationError(f"Missing required brief fields: {missing}")

        try:
            start_date = date.fromisoformat(payload["start_date"])
            end_date = date.fromisoformat(payload["end_date"])
        except Exception as exc:
            raise ValidationError(f"Invalid date format: {exc}") from exc

        return cls(
            destination=payload["destination"],
            start_date=start_date,
            end_date=end_date,
            budget_tier=payload["budget_tier"],
            group_type=payload["group_type"],
            pace=payload["pace"],
            raw_query=payload["raw_query"],
        )
