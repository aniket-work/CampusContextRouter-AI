#!/usr/bin/env python3
"""
CLI entry: layered context assembly + deterministic routing for campus facilities intake.

Experimental PoC only; not affiliated with any institution.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from rich.console import Console

from campus_router.context_layers import assemble_layers, build_index
from campus_router.plots import plot_bucket_distribution
from campus_router.reporting import print_context_bundle, print_routing_table
from campus_router.router import decide_route, compute_session_signals


def _demo_tickets() -> list[tuple[str, str, str, int, bool]]:
    """(id, building_code, text, hour_local, weekday)"""
    return [
        (
            "T-1001",
            "SCI-E",
            "Strong chemical odor near fume hood B2; two students reported eye irritation.",
            14,
            True,
        ),
        (
            "T-1002",
            "UNION",
            "Ballroom projector flickers during guest lecture; microphone drops every few minutes.",
            10,
            True,
        ),
        (
            "T-1003",
            "RES-N",
            "Loud bass from common room after midnight during finals week.",
            1,
            True,
        ),
        (
            "T-1004",
            "FIELD-H",
            "Three walkway lights near east gate are dark; path feels unsafe after practice.",
            21,
            False,
        ),
        (
            "T-1005",
            "LIB",
            "Archives room temperature climbing; humidity alarm not visible but room feels warm.",
            16,
            True,
        ),
    ]


def main() -> None:
    data_dir = ROOT / "data"
    index, buildings = build_index(data_dir)
    console = Console(width=100)

    rows: list[tuple[str, str, str, str, str]] = []
    buckets: list[str] = []

    for ticket_id, bcode, text, hour, weekday in _demo_tickets():
        session = compute_session_signals(text, hour, weekday)
        layered = assemble_layers(
            query_text=text,
            building_code=bcode,
            session=session,
            index=index,
            buildings=buildings,
            top_k=3,
        )
        bctx = buildings.get(bcode)
        decision = decide_route(
            free_text=text,
            layered=layered,
            building=bctx,
            session=session,
        )
        buckets.append(decision.bucket.value)
        rows.append(
            (
                ticket_id,
                bcode,
                decision.bucket.value,
                decision.priority,
                f"{decision.sla_hours:.1f}",
            )
        )

    # First ticket: show full layered context for transparency
    t0 = _demo_tickets()[0]
    session0 = compute_session_signals(t0[2], t0[3], t0[4])
    layered0 = assemble_layers(
        query_text=t0[2],
        building_code=t0[1],
        session=session0,
        index=index,
        buildings=buildings,
        top_k=3,
    )
    print_context_bundle(console, layered0)
    console.print()
    print_routing_table(console, rows)

    out_png = ROOT / "output" / "routing_bucket_distribution.png"
    plot_bucket_distribution(buckets, out_png)
    console.print(f"\n[dim]Wrote chart: {out_png}[/dim]")


if __name__ == "__main__":
    main()
