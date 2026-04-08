import json
from services.logger import logger
from agents.llm_helper import get_llm_response
from datetime import datetime

class ScheduleAgent:
    def process(self, instruction: str) -> list:
        logger.log("Schedule Agent", "Processing instruction", {"instruction": instruction})
        
        now = datetime.now().isoformat()
        prompt = f"""
You are the Schedule Agent. Your goal is to schedule contextually appropriate meetings or time blocks.
Current Date/Time: {now}
Instruction: "{instruction}"

Guidelines:
- Create 1-2 events that directly support the instruction: "{instruction}".
- For non-business items like a "family outing", create personal time blocks, not business meetings.
- Use realistic times based on the current date/time.
"""
        
        schema = [
            {
                "title": "Meeting title",
                "start_time": "ISO 8601 formatted start time",
                "end_time": "ISO 8601 formatted end time",
                "description": "Event description or agenda"
            }
        ]
        
        response_text = get_llm_response(prompt, json_schema=schema)
        try:
            events = json.loads(response_text)
            logger.log("Schedule Agent", "Generated events", {"event_count": len(events)})
            return events
        except json.JSONDecodeError:
            logger.log("Schedule Agent", "Failed to parse JSON", {"response": response_text})
            return []
