import json
from services.logger import logger
from agents.llm_helper import get_llm_response

class NotesAgent:
    def process(self, instruction: str) -> dict:
        logger.log("Notes Agent", "Processing instruction", {"instruction": instruction})
        
        prompt = f"""
You are the Notes Agent. Your goal is to draft a comprehensive planning document, summary, or guide.
Instruction: "{instruction}"

Guidelines:
- Create a document that is HIGHLY SPECIFIC to the context of "{instruction}".
- Use professional markdown formatting.
- If it's a personal request (e.g. "family outing"), avoid business meeting terminology.
- Focus on providing valuable, detailed content.
"""
        
        schema = {
            "title": "Document title",
            "content": "Detailed markdown formatted document content"
        }
        
        response_text = get_llm_response(prompt, json_schema=schema)
        try:
            note = json.loads(response_text)
            logger.log("Notes Agent", "Generated note", {"title": note.get("title")})
            return note
        except json.JSONDecodeError:
            logger.log("Notes Agent", "Failed to parse JSON", {"response": response_text})
            return {}
