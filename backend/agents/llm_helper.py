import os
import json
import re
import google.generativeai as genai
from services.logger import logger

# Try these models in order until one works
_MODELS_TO_TRY = [
    "gemini-2.0-flash",
    "gemini-1.5-flash",
    "gemini-1.5-flash-latest",
]

def _try_call_gemini(api_key: str, model_name: str, prompt: str) -> str:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(model_name)
    response = model.generate_content(prompt)
    raw = response.text.strip()
    # Strip any markdown code fences the model may have added
    cleaned = re.sub(r"^```(?:json)?\s*", "", raw, flags=re.MULTILINE)
    cleaned = re.sub(r"\s*```\s*$", "", cleaned, flags=re.MULTILINE).strip()
    return cleaned


def get_llm_response(prompt: str, json_schema=None) -> str:
    """
    Queries Gemini with an automatic model fallback chain.
    Falls back to a context-aware mock if all API calls fail or no key is set.
    """
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        logger.log("System", "No GEMINI_API_KEY — using context-aware mock.")
        return get_mock_response(prompt)

    full_prompt = prompt
    if json_schema:
        full_prompt += (
            f"\n\nIMPORTANT: Return ONLY valid raw JSON with no explanation, no markdown, "
            f"no code fences. Exactly match this schema:\n{json.dumps(json_schema, indent=2)}"
        )

    last_error = None
    for model_name in _MODELS_TO_TRY:
        try:
            result = _try_call_gemini(api_key, model_name, full_prompt)
            logger.log("System", f"Gemini response via {model_name}", {"chars": len(result)})
            return result
        except Exception as e:
            last_error = str(e)
            logger.log("System", f"Model {model_name} failed: {last_error}")
            continue

    logger.log("System", f"All Gemini models failed. Last error: {last_error}. Using mock.")
    return get_mock_response(prompt)


def get_mock_response(prompt: str) -> str:
    """
    Context-aware mock that extracts the subject from the prompt and generates
    relevant (though templated) tasks/events/notes for it.
    """
    from datetime import datetime, timedelta

    now = datetime.now()
    tomorrow = now + timedelta(days=1)
    next_week = now + timedelta(days=7)
    date_tomorrow = tomorrow.strftime("%Y-%m-%d")
    date_next_week = next_week.strftime("%Y-%m-%d")

    prompt_lower = prompt.lower()

    # ── Extract the instruction/subject from the prompt ──────────────────
    subject = "your request"
    for marker in ["instruction:", "user query:", "query:"]:
        if marker in prompt_lower:
            idx = prompt_lower.index(marker) + len(marker)
            subject = prompt[idx:].strip().strip('"').strip("'").split("\n")[0].strip()
            if len(subject) > 80:
                subject = subject[:80] + "..."
            break

    # ── Orchestrator plan ────────────────────────────────────────────────
    if "orchestrator agent" in prompt_lower or "chief of staff" in prompt_lower:
        return json.dumps({
            "steps": [
                {"agent": "task_agent",    "instruction": f"Create specific, actionable tasks for: {subject}"},
                {"agent": "schedule_agent","instruction": f"Schedule relevant meetings or time blocks for: {subject}"},
                {"agent": "notes_agent",   "instruction": f"Draft a clear planning document for: {subject}"}
            ]
        })

    # ── Task Agent ───────────────────────────────────────────────────────
    if "task agent" in prompt_lower:
        # Generate contextually relevant tasks from subject keywords
        tasks = _mock_tasks_for(subject)
        return json.dumps(tasks)

    # ── Schedule Agent ───────────────────────────────────────────────────
    if "schedule agent" in prompt_lower:
        events = _mock_events_for(subject, date_tomorrow, date_next_week)
        return json.dumps(events)

    # ── Notes Agent ──────────────────────────────────────────────────────
    if "notes agent" in prompt_lower:
        note = _mock_note_for(subject)
        return json.dumps(note)

    return json.dumps({"error": "Unknown prompt context for mock"})


# ── Context-aware mock generators ────────────────────────────────────────────

def _mock_tasks_for(subject: str) -> list:
    """Generate 4-5 relevant tasks based on subject keywords."""
    s = subject.lower()

    # Family / outing / trip / travel
    if any(w in s for w in ["family", "outing", "trip", "travel", "vacation", "holiday", "picnic", "park"]):
        return [
            {"title": "Choose destination & date", "description": f"Decide on the best venue and date for {subject}. Consider everyone's availability and preferences."},
            {"title": "Plan transportation & logistics", "description": "Arrange transport — car, carpool, or public transit. Check parking and travel time."},
            {"title": "Prepare food & supplies", "description": "Plan snacks, meals, and pack essentials like water, sunscreen, first aid, and entertainment for kids."},
            {"title": "Create activity itinerary", "description": "List activities planned for the outing with time slots so everyone knows what to expect."},
            {"title": "Confirm attendance & headcount", "description": "Check who's coming, ages of children if any, and any special requirements or dietary needs."},
        ]

    # Meeting / standup / sync
    if any(w in s for w in ["meeting", "standup", "sync", "call", "interview"]):
        return [
            {"title": "Prepare agenda", "description": f"Draft a clear agenda for {subject} with time-boxed topics and desired outcomes."},
            {"title": "Send calendar invites", "description": "Invite all required participants with the meeting link, location, and agenda attached."},
            {"title": "Gather pre-read materials", "description": "Compile any documents, reports, or data attendees should review beforehand."},
            {"title": "Assign note-taker & facilitator", "description": "Designate someone to take notes and another to keep the meeting on track."},
            {"title": "Follow up with action items", "description": "After the meeting, send a summary email with decisions made and owners for each action item."},
        ]

    # Launch / product / release
    if any(w in s for w in ["launch", "product", "release", "ship", "deploy"]):
        return [
            {"title": "Finalize launch checklist", "description": f"Review all pre-launch requirements for {subject} — QA, legal, marketing, and ops sign-offs."},
            {"title": "Brief all stakeholders", "description": "Conduct a launch briefing so sales, support, and leadership are aligned on messaging and timing."},
            {"title": "Prepare rollback plan", "description": "Document the rollback procedure in case of critical issues post-launch."},
            {"title": "Monitor launch metrics", "description": "Set up dashboards to track key metrics in real-time on launch day."},
            {"title": "Post-launch retrospective", "description": "Schedule a retro 48 hours after launch to capture learnings and celebrate wins."},
        ]

    # Project / plan / initiative / strategy
    if any(w in s for w in ["project", "plan", "initiative", "strategy", "program"]):
        return [
            {"title": "Define scope & objectives", "description": f"Clearly articulate the goals, deliverables, and success metrics for {subject}."},
            {"title": "Identify team & responsibilities", "description": "Map out who owns what, with clear RACI assignments for each workstream."},
            {"title": "Build project timeline", "description": "Create a milestone-based timeline with key dates, dependencies, and buffer time."},
            {"title": "Set up communication cadence", "description": "Agree on recurring check-ins, reporting structure, and escalation paths."},
            {"title": "Risk assessment & mitigation", "description": "Identify top 3-5 risks with likelihood, impact, and mitigation strategies."},
        ]

    # Default — generic but still relevant to the subject
    return [
        {"title": f"Define goals for '{subject}'", "description": "Clearly outline what success looks like and the key outcomes you want to achieve."},
        {"title": "Identify key people & resources", "description": "List everyone involved and what's needed — time, budget, tools, or support."},
        {"title": "Break into concrete next steps", "description": "Map out the first 3-5 concrete actions with owners and deadlines."},
        {"title": "Set a realistic timeline", "description": "Assign dates to each step and build in buffer for unexpected delays."},
        {"title": "Review & confirm completion", "description": "Schedule a final check-in to ensure all steps are done and the goal is achieved."},
    ]


def _mock_events_for(subject: str, date1: str, date2: str) -> list:
    s = subject.lower()

    if any(w in s for w in ["family", "outing", "trip", "picnic", "vacation"]):
        return [
            {
                "title": f"Family Outing — {subject[:40]}",
                "start_time": f"{date1}T10:00:00",
                "end_time":   f"{date1}T16:00:00",
                "description": f"Block time for the planned family outing: {subject}. Leave morning, return by evening."
            },
            {
                "title": "Pre-outing prep time",
                "start_time": f"{date1}T08:00:00",
                "end_time":   f"{date1}T09:30:00",
                "description": "Pack bags, load the car, prep food and supplies before heading out."
            }
        ]

    return [
        {
            "title": f"Kickoff: {subject[:50]}",
            "start_time": f"{date1}T09:00:00",
            "end_time":   f"{date1}T10:00:00",
            "description": f"Initial planning and alignment session for: {subject}"
        },
        {
            "title": f"Review & check-in: {subject[:40]}",
            "start_time": f"{date2}T14:00:00",
            "end_time":   f"{date2}T15:00:00",
            "description": "Midpoint review to assess progress and resolve any blockers."
        }
    ]


def _mock_note_for(subject: str) -> dict:
    s = subject.lower()

    if any(w in s for w in ["family", "outing", "trip", "picnic", "vacation"]):
        return {
            "title": f"Family Outing Plan — {subject[:50]}",
            "content": (
                f"# Family Outing Plan\n\n"
                f"**Request:** {subject}\n\n"
                f"## Overview\n"
                f"A fun and well-organized outing for the whole family. This document covers "
                f"destination options, logistics, packing list, and activity ideas.\n\n"
                f"## Destination Options\n"
                f"- Local park or nature reserve\n"
                f"- Beach or lakeside spot\n"
                f"- Zoo, museum, or theme park\n"
                f"- Hiking trail (family-friendly)\n\n"
                f"## Packing Checklist\n"
                f"| Item | Notes |\n"
                f"|------|-------|\n"
                f"| Snacks & water | Enough for everyone |\n"
                f"| Sunscreen | SPF 30+ |\n"
                f"| First aid kit | Basic essentials |\n"
                f"| Camera / phone | For memories |\n"
                f"| Kids' entertainment | Games, books, frisbee |\n"
                f"| Blanket / chairs | For sitting outdoors |\n\n"
                f"## Activity Plan\n"
                f"1. **Morning** — Travel to destination, set up\n"
                f"2. **Mid-morning** — Outdoor games / exploration\n"
                f"3. **Lunch** — Picnic or local restaurant\n"
                f"4. **Afternoon** — Main activity (park, hike, etc.)\n"
                f"5. **Evening** — Head home, debrief over dinner\n\n"
                f"## Notes\n"
                f"- Check weather 2 days before and have a backup plan\n"
                f"- Confirm everyone's availability and dietary needs\n"
                f"- Keep it relaxed — the goal is fun, not perfection! 🎉"
            )
        }

    return {
        "title": f"Planning Document — {subject[:60]}",
        "content": (
            f"# Planning Document\n\n"
            f"**Topic:** {subject}\n\n"
            f"## Objective\n"
            f"Successfully execute the plan for: _{subject}_\n\n"
            f"## Key Actions\n"
            f"1. Define the goal clearly with all stakeholders\n"
            f"2. Assign ownership for each task\n"
            f"3. Set deadlines and track progress weekly\n"
            f"4. Communicate status updates to all involved parties\n"
            f"5. Review outcomes and document learnings\n\n"
            f"## Timeline\n"
            f"| Phase | Duration | Owner |\n"
            f"|-------|----------|-------|\n"
            f"| Planning | Week 1 | Lead |\n"
            f"| Execution | Week 2–3 | Team |\n"
            f"| Review | Week 4 | All |\n\n"
            f"## Next Steps\n"
            f"Review this document with your team and assign owners to each action item."
        )
    }
