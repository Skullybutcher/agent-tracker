from __future__ import annotations


# Maps agent name -> agent data dictionary.
agents: dict[str, dict[str, object]] = {}

# Stores all usage event dictionaries, in append-only order.
usage_logs: list[dict[str, object]] = []

# Tracks processed request IDs to support idempotent usage ingestion.
seen_request_ids: set[str] = set()

# Maps target agent name -> total accumulated usage units.
usage_totals: dict[str, int] = {}

