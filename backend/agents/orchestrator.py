import json
from services.logger import logger
from agents.llm_helper import get_llm_response
from agents.task_agent import TaskAgent
from agents.schedule_agent import ScheduleAgent
from agents.notes_agent import NotesAgent
from agents.execution_agent import ExecutionAgent

class Orchestrator:
    def __init__(self):
        self.task_agent = TaskAgent()
        self.schedule_agent = ScheduleAgent()
        self.notes_agent = NotesAgent()
        self.execution_agent = ExecutionAgent()

    def process_query(self, user_query: str) -> dict:
        logger.log("Orchestrator", "Received query", {"query": user_query})

        prompt = f"""
You are the Chief of Staff orchestrator agent. Your job is to break down a user's request into a precise, actionable plan.
Assign tasks to these sub-agents:
- task_agent: For concrete to-do items and checklists.
- schedule_agent: For calendar events, time blocks, or meetings.
- notes_agent: For drafting guides, documents, or planning reports.

CRITICAL: 
1. DO NOT be generic. Every instruction you provide to a sub-agent must be HIGHLY SPECIFIC to the user's request: "{user_query}".
2. If the user asks about a "family outing", do not create business tasks.
3. If the user asks for "time planning", make sure the schedule_agent is used.

User Query: "{user_query}"
"""

        schema = {
            "steps": [
                {
                    "agent": "One of: task_agent, schedule_agent, notes_agent",
                    "instruction": f"Specific instructions for that agent focusing ONLY on: {user_query}. Do not include generic placeholders."
                }
            ]
        }

        response_text = get_llm_response(prompt, json_schema=schema)
        try:
            plan = json.loads(response_text)
            steps = plan.get("steps", [])
            logger.log("Orchestrator", "Plan generated", {"steps_count": len(steps)})
        except json.JSONDecodeError:
            logger.log("Orchestrator", "Failed to parse plan JSON, using default 3-step plan", {"response": response_text[:200]})
            # Fallback: use the user query directly in a default 3-step plan
            steps = [
                {"agent": "task_agent",     "instruction": f"Create specific actionable tasks for: {user_query}"},
                {"agent": "schedule_agent", "instruction": f"Schedule appropriate time blocks or meetings for: {user_query}"},
                {"agent": "notes_agent",    "instruction": f"Draft a planning document or guide for: {user_query}"},
            ]

        final_response = {
            "message": "Plan executed successfully",
            "tasks": [],
            "events": [],
            "notes": [],
            "execution_log": []
        }

        for step in steps:
            agent_name = step.get("agent", "").strip()
            instruction = step.get("instruction", "")

            # Ensure the original user query is always embedded in the instruction
            if user_query.lower() not in instruction.lower():
                instruction = f"{instruction} (User request: {user_query})"

            payload = None
            if agent_name == "task_agent":
                payload = self.task_agent.process(instruction)
            elif agent_name == "schedule_agent":
                payload = self.schedule_agent.process(instruction)
            elif agent_name == "notes_agent":
                payload = self.notes_agent.process(instruction)
            else:
                logger.log("Orchestrator", f"Unknown agent: {agent_name}")
                continue

            if payload:
                exec_results = self.execution_agent.execute(agent_name, payload)

                if agent_name == "task_agent":
                    final_response["tasks"].extend(exec_results)
                elif agent_name == "schedule_agent":
                    final_response["events"].extend(exec_results)
                elif agent_name == "notes_agent":
                    final_response["notes"].extend(exec_results)

        return final_response
