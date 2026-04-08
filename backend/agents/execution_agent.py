from services.logger import logger
from tools.task_tool import create_task
from tools.calendar_tool import create_calendar_event
from tools.docs_tool import create_doc

class ExecutionAgent:
    def execute(self, agent_name: str, payload: list | dict) -> list:
        """
        Takes the structured output from a sub-agent and calls the corresponding tools.
        Returns a list of execution results.
        """
        results = []
        logger.log("Execution Agent", "Executing payload", {"agent": agent_name, "payload_type": type(payload).__name__})
        
        if agent_name == "task_agent":
            # Payload is a list of tasks
            for item in payload:
                res = create_task(
                    title=item.get("title", "Untitled Task"),
                    description=item.get("description", "")
                )
                results.append(res)
                
        elif agent_name == "schedule_agent":
            # Payload is a list of events
            for item in payload:
                res = create_calendar_event(
                    title=item.get("title", "Untitled Event"),
                    start_time=item.get("start_time", ""),
                    end_time=item.get("end_time", ""),
                    description=item.get("description", "")
                )
                results.append(res)
                
        elif agent_name == "notes_agent":
            # Payload is a single note dict
            if isinstance(payload, dict) and "title" in payload and "content" in payload:
                res = create_doc(
                    title=payload.get("title", "Untitled Doc"),
                    content=payload.get("content", "")
                )
                results.append(res)
        
        return results
