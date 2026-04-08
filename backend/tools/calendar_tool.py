from services.db_service import db
from services.logger import logger
from tools.google_auth import get_credentials_safe
from googleapiclient.discovery import build

def create_calendar_event(title: str, start_time: str, end_time: str, description: str = "") -> dict:
    """
    Creates a calendar event.
    - If Google OAuth token exists: pushes to live Google Calendar.
    - Otherwise: saves to local DB only (mock mode).
    """
    logger.log("Execution Agent", "Calling create_calendar_event tool", {
        "title": title, "start_time": start_time, "end_time": end_time
    })

    source = "local_db"
    google_event_link = None

    creds = get_credentials_safe()
    if creds:
        try:
            service = build('calendar', 'v3', static_discovery=False, credentials=creds)

            event_body = {
                'summary': title,
                'description': description,
                'start': {
                    'dateTime': start_time,
                    'timeZone': 'UTC',
                },
                'end': {
                    'dateTime': end_time,
                    'timeZone': 'UTC',
                },
            }

            event = service.events().insert(calendarId='primary', body=event_body).execute()
            source = "live_google_calendar"
            google_event_link = event.get('htmlLink')
            logger.log("Execution Agent", "Successfully pushed to Google Calendar", {"link": google_event_link})
        except Exception as e:
            logger.log("System", f"Google Calendar API Error: {str(e)}. Saving to local DB only.")
            source = "local_db"
    else:
        logger.log("System", "No Google OAuth token — saving calendar event to local DB only.")

    event_id = db.add_event(title=title, start_time=start_time, end_time=end_time, description=description)

    return {
        "status": "success",
        "event_id": event_id,
        "title": title,
        "start_time": start_time,
        "end_time": end_time,
        "description": description,
        "source": source,
        "google_link": google_event_link,
    }
