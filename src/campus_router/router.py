"""Rule-assisted routing from layered context (no external LLM in core PoC)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import Enum

from campus_router.context_layers import BuildingContext, LayeredContext, SessionSignals


class RouteBucket(str, Enum):
    HVAC = "hvac"
    SAFETY_EHS = "safety_ehs"
    AV = "classroom_av"
    GROUNDS = "grounds"
    ACCESS = "accessibility"
    PLUMBING = "plumbing"
    LOCK_SECURITY = "lock_security"
    GENERAL = "general_facilities"


@dataclass(frozen=True)
class RoutingDecision:
    bucket: RouteBucket
    priority: str
    sla_hours: float
    rationale: str


_URGENCY_WORDS = [
    (r"\b(leak|flooding|flood|spill|water)\b", 0.35),
    (r"\b(smoke|fire|odor|fume|chemical)\b", 0.45),
    (r"\b(elevator|stuck|door won\'t open|door wont open)\b", 0.25),
    (r"\b(no heat|no ac|freezing|overheat)\b", 0.25),
    (r"\b(projector|microphone|av|audio|display)\b", 0.15),
    (r"\b(light|outage|dark|walkway)\b", 0.12),
]


def _urgency_hint(text: str) -> float:
    t = text.lower()
    score = 0.0
    for rx, w in _URGENCY_WORDS:
        if re.search(rx, t):
            score += w
    return min(1.0, score)


def _session_signals_from_text(text: str, hour_local: int, weekday: bool) -> SessionSignals:
    return SessionSignals(
        hour_local=hour_local,
        weekday=weekday,
        urgency_hint_score=_urgency_hint(text),
    )


def _adjust_bucket_from_keywords(text: str) -> RouteBucket | None:
    t = text.lower()
    if re.search(r"\b(loud|noise|quiet hours|bass)\b", t):
        return RouteBucket.GENERAL
    if re.search(r"\b(temperature|humidity|climate|warm room|overheat)\b", t):
        return RouteBucket.HVAC
    if re.search(r"\b(fume|hood|chemical|lab)\b", t):
        return RouteBucket.SAFETY_EHS
    if re.search(r"\b(projector|microphone|av|display|speaker)\b", t):
        return RouteBucket.AV
    if re.search(r"\b(elevator|door opener|accessibility|wheelchair)\b", t):
        return RouteBucket.ACCESS
    if re.search(r"\b(leak|water|pipe|drain|toilet)\b", t):
        return RouteBucket.PLUMBING
    if re.search(r"\b(lock|card reader|perimeter)\b", t):
        return RouteBucket.LOCK_SECURITY
    if re.search(r"\b(light|lamp|walkway|grounds|outdoor)\b", t):
        return RouteBucket.GROUNDS
    if re.search(r"\b(hvac|heat|ac|cooling|vent)\b", t):
        return RouteBucket.HVAC
    return None


def _topic_from_retrieval(ctx: LayeredContext) -> str | None:
    if not ctx.retrieved:
        return None
    return ctx.retrieved[0].chunk.topic


def decide_route(
    *,
    free_text: str,
    layered: LayeredContext,
    building: BuildingContext | None,
    session: SessionSignals,
) -> RoutingDecision:
    """
    Deterministic routing: combine keyword hints, top retrieved topic, and session signals.
    """

    topic = _topic_from_retrieval(layered)
    keyword_bucket = _adjust_bucket_from_keywords(free_text)

    bucket: RouteBucket
    if keyword_bucket is not None:
        bucket = keyword_bucket
    elif topic == "laboratory":
        bucket = RouteBucket.SAFETY_EHS
    elif topic == "classroom_av":
        bucket = RouteBucket.AV
    elif topic == "accessibility":
        bucket = RouteBucket.ACCESS
    elif topic == "grounds":
        bucket = RouteBucket.GROUNDS
    elif topic == "hvac":
        bucket = RouteBucket.HVAC
    elif topic == "plumbing":
        bucket = RouteBucket.PLUMBING
    elif topic == "security":
        bucket = RouteBucket.LOCK_SECURITY
    else:
        bucket = RouteBucket.GENERAL

    # Priority / SLA escalation
    urgency_score = session.urgency_hint_score

    priority = "P2"
    sla = 48.0

    if bucket in (RouteBucket.SAFETY_EHS, RouteBucket.PLUMBING) and urgency_score > 0.3:
        priority = "P0"
        sla = 4.0
    elif bucket == RouteBucket.ACCESS:
        priority = "P1"
        sla = 8.0
    elif bucket == RouteBucket.AV and building and building.hours_profile in (
        "lab_heavy",
        "extended",
    ):
        priority = "P1"
        sla = 12.0
    elif bucket == RouteBucket.HVAC and urgency_score > 0.2:
        priority = "P1"
        sla = 24.0
    elif bucket == RouteBucket.GROUNDS:
        priority = "P2"
        sla = 72.0

    rationale_parts = [
        f"keyword/retrieval path -> {bucket.value}",
    ]
    if topic:
        rationale_parts.append(f"top policy topic: {topic}")
    if building:
        rationale_parts.append(f"zone {building.zone} hours_profile {building.hours_profile}")

    return RoutingDecision(
        bucket=bucket,
        priority=priority,
        sla_hours=sla,
        rationale="; ".join(rationale_parts),
    )


def compute_session_signals(text: str, hour_local: int, weekday: bool) -> SessionSignals:
    return _session_signals_from_text(text, hour_local, weekday)
