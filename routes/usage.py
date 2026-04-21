from __future__ import annotations

from fastapi import APIRouter, HTTPException

import storage
from models import UsageLog


router = APIRouter(prefix="/usage", tags=["usage"])
summary_router = APIRouter(tags=["usage"])


@router.post("")
def log_usage(body: UsageLog) -> dict[str, str]:
	if body.target not in storage.agents:
		raise HTTPException(status_code=404, detail="Agent not found")

	if body.request_id in storage.seen_request_ids:
		return {"status": "duplicate", "message": "request_id already processed"}

	storage.seen_request_ids.add(body.request_id)
	storage.usage_totals[body.target] = storage.usage_totals.get(body.target, 0) + body.units
	storage.usage_logs.append(body.model_dump())

	return {"status": "ok", "message": "Usage logged"}


@summary_router.get("/usage-summary", response_model=dict[str, int])
def usage_summary() -> dict[str, int]:
	return storage.usage_totals

