from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional


@dataclass(frozen=True)
class CategorySpec:
    name: str
    title: str
    tier: str
    description: str
    consequence: str
    paths: tuple[str, ...] = ()
    command: tuple[str, ...] = ()
    profiles: tuple[str, ...] = ()
    process_keywords: tuple[str, ...] = ()
    reversible: bool = True
    report_only: bool = False
    requires_explicit_category: bool = False


@dataclass
class Finding:
    category: str
    title: str
    tier: str
    kind: str
    target: str
    estimated_bytes: int
    consequence: str
    reversible: bool
    report_only: bool
    exists: bool = True
    scan_complete: bool = True
    last_modified_epoch: Optional[float] = None
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "Finding":
        return cls(**value)


@dataclass
class PlanItem:
    item_id: str
    category: str
    title: str
    tier: str
    kind: str
    target: str
    estimated_bytes: int
    consequence: str
    reversible: bool
    command: list[str] = field(default_factory=list)
    source_fingerprint: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "PlanItem":
        return cls(**value)


@dataclass
class CleanupPlan:
    schema_version: int
    plan_id: str
    created_at: str
    hostname: str
    platform: str
    home: str
    profile: str
    estimated_bytes: int
    item_count: int
    large_plan: bool
    irreversible_count: int
    items: list[PlanItem]
    digest: str = ""
    confirmation_token: str = ""

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["items"] = [item.to_dict() for item in self.items]
        return data

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "CleanupPlan":
        data = dict(value)
        data["items"] = [PlanItem.from_dict(item) for item in data.get("items", [])]
        return cls(**data)


@dataclass
class ActionResult:
    item_id: str
    category: str
    target: str
    status: str
    estimated_bytes: int
    measured_bytes: int
    reversible: bool
    message: str
    quarantine_path: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Transaction:
    schema_version: int
    transaction_id: str
    plan_id: str
    plan_digest: str
    started_at: str
    completed_at: str
    hostname: str
    home: str
    free_before: int
    free_after: int
    net_free_bytes: int
    status: str
    results: list[ActionResult]

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["results"] = [result.to_dict() for result in self.results]
        return data
