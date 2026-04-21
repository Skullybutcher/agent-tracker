from __future__ import annotations

import uuid

from fastapi import APIRouter, HTTPException

import storage
from models import AgentCreate, AgentResponse
from utils import extract_tags


router = APIRouter(prefix="/agents", tags=["agents"])
search_router = APIRouter(tags=["agents"])


@router.post("", response_model=AgentResponse)
def create_agent(body: AgentCreate) -> AgentResponse:
	if body.name in storage.agents:
		raise HTTPException(status_code=409, detail="Agent already exists")

	agent_id = str(uuid.uuid4())
	tags = extract_tags(body.description)

	agent_data = {
		"id": agent_id,
		"name": body.name,
		"description": body.description,
		"endpoint": body.endpoint,
		"tags": tags,
	}
	storage.agents[body.name] = agent_data

	return AgentResponse(**agent_data)


@router.get("", response_model=list[AgentResponse])
def list_agents() -> list[AgentResponse]:
	return [AgentResponse(**agent) for agent in storage.agents.values()]


@search_router.get("/search", response_model=list[AgentResponse], include_in_schema=True)
def search_agents(q: str) -> list[AgentResponse]:
	query = q.casefold()
	matches: list[AgentResponse] = []

	for agent in storage.agents.values():
		name = str(agent.get("name", ""))
		description = str(agent.get("description", ""))
		if query in name.casefold() or query in description.casefold():
			matches.append(AgentResponse(**agent))

	return matches

