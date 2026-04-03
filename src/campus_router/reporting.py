"""Terminal tables and merged context dumps."""

from __future__ import annotations

from rich.console import Console
from rich.table import Table

from campus_router.context_layers import LayeredContext
from campus_router.router import RoutingDecision


def print_context_bundle(console: Console, layered: LayeredContext) -> None:
    console.print("[bold]--- Layered context (assembled) ---[/bold]")
    console.print(layered.policy_block)
    console.print()
    console.print(layered.place_block)
    console.print()
    console.print(layered.signal_block)


def print_routing_table(
    console: Console,
    rows: list[tuple[str, str, str, str, str]],
) -> None:
    table = Table(title="Campus facilities intake (batch routing)")
    table.add_column("Ticket", style="cyan", no_wrap=True)
    table.add_column("Building", style="magenta")
    table.add_column("Route", style="green")
    table.add_column("Pri", justify="center")
    table.add_column("SLA h", justify="right")

    for ticket_id, building, route, pri, sla in rows:
        table.add_row(ticket_id, building, route, pri, sla)

    console.print(table)
