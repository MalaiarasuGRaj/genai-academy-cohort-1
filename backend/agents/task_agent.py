import json
from services.logger import logger
from agents.llm_helper import get_llm_response

class TaskAgent:
    def process(self, instruction: str) -> list:
        logger.log("Task Agent", "Processing instruction", {"instruction": instruction})
        
        prompt = f"""
You are the Task Agent. Your goal is to convert the user's specific instruction into a detailed, actionable checklist.
Instruction: "{instruction}"

Guidelines:
- Create 3-5 tasks that are HIGHLY RELEVANT to the context of "{instruction}".
- Do not use generic boilerplate tasks like "Identify stakeholders" or "Define goals" unless they are specifically part of the request.
- Ensure the tasks are concrete and ready to be checked off.
"""
        
        schema = [
            {
                "title": "Short string title of task",
                "description": "More detailed description of the task"
            }
        ]
        
        response_text = get_llm_response(prompt, json_schema=schema)
        try:
            tasks = json.loads(response_text)
            logger.log("Task Agent", "Generated tasks", {"task_count": len(tasks)})
            return tasks
        except json.JSONDecodeError:
            logger.log("Task Agent", "Failed to parse JSON", {"response": response_text})
            return []
