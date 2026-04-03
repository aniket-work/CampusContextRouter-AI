"""Compose layered context blocks for routing decisions."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from campus_router.retrieval import PolicyChunk, PolicyIndex, RetrievedChunk, load_policies


@dataclass(frozen=True)
class BuildingContext:
    code: str
    name: str
    zone: str
    hours_profile: str
    risk_notes: str


@dataclass(frozen=True)
class SessionSignals:
    hour_local: int
    weekday: bool
    urgency_hint_score: float


@dataclass(frozen=True)
class LayeredContext:
    """Single prompt-ready bundle for downstream routing."""

    policy_block: str
    place_block: str
    signal_block: str
    retrieved: list[RetrievedChunk]


def load_buildings(data_dir: Path) -> dict[str, BuildingContext]:
    path = data_dir / "buildings.json"
    raw: list[dict[str, Any]] = json.loads(path.read_text(encoding="utf-8"))
    out: dict[str, BuildingContext] = {}
    for b in raw:
        bctx = BuildingContext(
            code=b["code"],
            name=b["name"],
            zone=b["zone"],
            hours_profile=b["hours_profile"],
            risk_notes=b["risk_notes"],
        )
        out[b["code"]] = bctx
    return out


def _format_policy_block(chunks: list[RetrievedChunk]) -> str:
    lines: list[str] = ["POLICY SNIPPETS (retrieved)"]
    for r in chunks:
        lines.append(
            f"- [{r.chunk.chunk_id}] score={r.score:.3f} topic={r.chunk.topic}: {r.chunk.text}"
        )
    return "\n".join(lines)


def _format_place_block(building: BuildingContext | None) -> str:
    if building is None:
        return "PLACE CONTEXT: unknown building; use default zone batching."
    return (
        "PLACE CONTEXT\n"
        f"- Building: {building.code} ({building.name})\n"
        f"- Zone: {building.zone}\n"
        f"- Hours profile: {building.hours_profile}\n"
        f"- Risk notes: {building.risk_notes}"
    )


def _format_signal_block(signals: SessionSignals) -> str:
    day = "weekday" if signals.weekday else "weekend"
    return (
        "SESSION SIGNALS\n"
        f"- Local hour: {signals.hour_local} ({day})\n"
        f"- urgency_hint_score: {signals.urgency_hint_score:.2f} (0=calm, 1=hot)"
    )


def assemble_layers(
    *,
    query_text: str,
    building_code: str | None,
    session: SessionSignals,
    index: PolicyIndex,
    buildings: dict[str, BuildingContext],
    top_k: int = 3,
) -> LayeredContext:
    retrieved = index.top_k(query_text, k=top_k)
    policy_block = _format_policy_block(retrieved)
    if not retrieved:
        policy_block = "POLICY SNIPPETS: (no retrieval match; use baseline routing rules)"

    b = buildings.get(building_code) if building_code else None
    place_block = _format_place_block(b)
    signal_block = _format_signal_block(session)

    return LayeredContext(
        policy_block=policy_block,
        place_block=place_block,
        signal_block=signal_block,
        retrieved=retrieved,
    )


def build_index(data_dir: Path) -> tuple[PolicyIndex, dict[str, BuildingContext]]:
    chunks = load_policies(data_dir)
    return PolicyIndex(chunks), load_buildings(data_dir)
