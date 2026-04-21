from __future__ import annotations

import requests
import streamlit as st


st.set_page_config(page_title="Agent Platform", page_icon="🤖", layout="wide")


API_BASE_URL = "http://127.0.0.1:8000"


def _agents_to_rows(agents: list[dict]) -> list[dict]:
	rows: list[dict] = []
	for agent in agents:
		tags = agent.get("tags", [])
		if isinstance(tags, list):
			tags_text = ", ".join(str(t) for t in tags)
		else:
			tags_text = str(tags)

		rows.append(
			{
				"name": agent.get("name", ""),
				"description": agent.get("description", ""),
				"endpoint": agent.get("endpoint", ""),
				"tags": tags_text,
			}
		)
	return rows


st.sidebar.title("Navigation")
page = st.sidebar.radio(
	"Go to",
	["🏠 Overview", "➕ Register Agent", "🔍 Search Agents", "📊 Usage"],
	label_visibility="collapsed",
)


if page == "🏠 Overview":
	st.title("🏠 Overview")

	agents: list[dict] = []
	usage_summary: dict[str, int] = {}

	try:
		resp_agents = requests.get(f"{API_BASE_URL}/agents", timeout=5)
		resp_agents.raise_for_status()
		agents = resp_agents.json()
	except requests.RequestException:
		st.error("Cannot connect to API. Is the FastAPI server running?")
		st.stop()

	try:
		resp_summary = requests.get(f"{API_BASE_URL}/usage-summary", timeout=5)
		resp_summary.raise_for_status()
		usage_summary = resp_summary.json()
	except requests.RequestException:
		st.error("Cannot connect to API. Is the FastAPI server running?")
		st.stop()

	total_agents = len(agents)
	total_usage_units = sum(int(v) for v in usage_summary.values()) if usage_summary else 0

	col1, col2 = st.columns(2)
	col1.metric("Registered agents", total_agents)
	col2.metric("Total usage units", total_usage_units)

	st.subheader("All Agents")
	st.dataframe(_agents_to_rows(agents), use_container_width=True)


elif page == "➕ Register Agent":
	st.title("➕ Register Agent")

	if st.session_state.get("_clear_register_inputs", False):
		st.session_state["reg_name"] = ""
		st.session_state["reg_description"] = ""
		st.session_state["reg_endpoint"] = ""
		st.session_state["_clear_register_inputs"] = False

	register_success_message = st.session_state.pop("_register_success_message", None)
	if register_success_message:
		st.success(register_success_message)

	if "reg_name" not in st.session_state:
		st.session_state.reg_name = ""
	if "reg_description" not in st.session_state:
		st.session_state.reg_description = ""
	if "reg_endpoint" not in st.session_state:
		st.session_state.reg_endpoint = ""

	name = st.text_input("Name", key="reg_name")
	description = st.text_input("Description", key="reg_description")
	endpoint = st.text_input("Endpoint", key="reg_endpoint")

	if st.button("Register Agent"):
		payload = {"name": name, "description": description, "endpoint": endpoint}

		try:
			resp = requests.post(f"{API_BASE_URL}/agents", json=payload, timeout=5)
		except requests.RequestException:
			st.error("Cannot connect to API. Is the FastAPI server running?")
			st.stop()

		if resp.status_code == 200:
			data = resp.json()
			tags = data.get("tags", [])
			st.session_state["_register_success_message"] = f"Agent registered! Tags: {tags}"
			st.session_state["_clear_register_inputs"] = True
			st.rerun()
		elif resp.status_code == 409:
			st.warning("Agent already exists")
		elif resp.status_code == 422:
			st.error("Missing required fields")
		else:
			st.error(f"Unexpected error: {resp.status_code} {resp.text}")


elif page == "🔍 Search Agents":
	st.title("🔍 Search Agents")

	query = st.text_input("Search by name or description")

	try:
		if query.strip() == "":
			resp = requests.get(f"{API_BASE_URL}/agents", timeout=5)
		else:
			resp = requests.get(f"{API_BASE_URL}/search", params={"q": query}, timeout=5)
		resp.raise_for_status()
		results = resp.json()
	except requests.RequestException:
		st.error("Cannot connect to API. Is the FastAPI server running?")
		st.stop()

	if not results and query.strip() != "":
		st.info(f"No agents found for '{query}'")

	st.dataframe(_agents_to_rows(results), use_container_width=True)


elif page == "📊 Usage":
	st.title("📊 Usage")

	tab_log, tab_summary = st.tabs(["Log Usage", "Usage Summary"])

	with tab_log:
		st.subheader("Log Usage")

		if "usage_caller" not in st.session_state:
			st.session_state.usage_caller = ""
		if "usage_target" not in st.session_state:
			st.session_state.usage_target = ""
		if "usage_request_id" not in st.session_state:
			st.session_state.usage_request_id = ""

		caller = st.text_input("Caller", key="usage_caller")
		target = st.text_input("Target", key="usage_target")
		request_id = st.text_input("Request ID", key="usage_request_id")
		units = st.number_input("Units", min_value=1, step=1)

		if st.button("Log Usage"):
			payload = {
				"caller": caller,
				"target": target,
				"units": int(units),
				"request_id": request_id,
			}

			try:
				resp = requests.post(f"{API_BASE_URL}/usage", json=payload, timeout=5)
			except requests.RequestException:
				st.error("Cannot connect to API. Is the FastAPI server running?")
				st.stop()

			if resp.status_code == 404:
				st.error("Target agent not found")
			elif resp.status_code != 200:
				st.error(f"Unexpected error: {resp.status_code} {resp.text}")
			else:
				data = resp.json()
				if data.get("status") == "duplicate":
					st.warning("Duplicate request_id — not counted")
				else:
					st.success("Usage logged")

	with tab_summary:
		st.subheader("Usage Summary")

		try:
			resp = requests.get(f"{API_BASE_URL}/usage-summary", timeout=5)
			resp.raise_for_status()
			summary = resp.json()
		except requests.RequestException:
			st.error("Cannot connect to API. Is the FastAPI server running?")
			st.stop()

		if not summary:
			st.info("No usage logged yet")
		else:
			chart_rows = [{"agent": k, "units": int(v)} for k, v in summary.items()]
			st.bar_chart(chart_rows, x="agent", y="units")
			st.dataframe(chart_rows, use_container_width=True)

