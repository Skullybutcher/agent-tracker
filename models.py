from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class AgentCreate(BaseModel):
	model_config = ConfigDict(extra="forbid")

	name: str = Field(description="Human-readable agent name.")
	description: str = Field(description="Short description of what the agent does.")
	endpoint: str = Field(description="Agent endpoint URL or address used to invoke the agent.")


class AgentResponse(BaseModel):
	model_config = ConfigDict(extra="forbid")

	id: str = Field(description="Unique identifier for the agent.")
	name: str = Field(description="Human-readable agent name.")
	description: str = Field(description="Short description of what the agent does.")
	endpoint: str = Field(description="Agent endpoint URL or address used to invoke the agent.")
	tags: list[str] = Field(default_factory=list, description="Tags associated with the agent.")


class UsageLog(BaseModel):
	model_config = ConfigDict(extra="forbid")

	caller: str = Field(description="Identifier for the caller making the request.")
	target: str = Field(description="Identifier for the target agent or resource.")
	units: int = Field(description="Usage units consumed by the request.")
	request_id: str = Field(description="Unique request identifier for correlating usage records.")


class UsageSummary(BaseModel):
	model_config = ConfigDict(extra="forbid")

	summary: dict[str, int] = Field(
		description="Aggregate usage totals keyed by a string label (for example, caller or target)."
	)

