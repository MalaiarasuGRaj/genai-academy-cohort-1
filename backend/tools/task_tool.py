from services.db_service import db
from services.logger import logger
from tools.google_auth import get_credentials_safe
from googleapiclient.discovery import build

def create_task(title: str, description: str = "") -> dict:
    """
    Creates a task.
    - If Google OAuth token exists: pushes to live Google Tasks.
    - Otherwise: saves to local DB only (mock mode).
    """
    logger.log("Execution Agent", "Calling create_task tool", {"title": title})

    source = "local_db"
    google_task_id = None

    creds = get_credentials_safe()
    if creds:
        try:
            service = build('tasks', 'v1', static_discovery=False, credentials=creds)

            task_body = {
                'title': title,
                'notes': description
            }

            task = service.tasks().insert(tasklist='@default', body=task_body).execute()
            source = "live_google_tasks"
            google_task_id = task.get('id')
            logger.log("Execution Agent", "Successfully pushed to Google Tasks", {"task_id": google_task_id})
        except Exception as e:
            logger.log("System", f"Google Tasks API Error: {str(e)}. Saving to local DB only.")
            source = "local_db"
    else:
        logger.log("System", "No Google OAuth token — saving task to local DB only.")

    task_id = db.add_task(title=title, description=description)

    return {
        "status": "success",
        "task_id": task_id,
        "title": title,
        "description": description,
        "source": source,
        "google_task_id": google_task_id,
    }
