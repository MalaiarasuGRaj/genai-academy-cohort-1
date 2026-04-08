from services.db_service import db
from services.logger import logger
from tools.google_auth import get_credentials_safe
from googleapiclient.discovery import build

def create_doc(title: str, content: str) -> dict:
    """
    Creates a document/note.
    - If Google OAuth token exists: publishes to live Google Docs.
    - Otherwise: saves to local DB only (mock mode).
    Always returns the content so the frontend can display it.
    """
    logger.log("Execution Agent", "Calling create_doc tool", {
        "title": title, "content_length": len(content)
    })

    source = "local_db"
    google_doc_id = None
    google_doc_link = None

    creds = get_credentials_safe()
    if creds:
        try:
            service = build('docs', 'v1', static_discovery=False, credentials=creds)

            # 1. Create a blank document with the title
            doc = service.documents().create(body={'title': title}).execute()
            google_doc_id = doc.get('documentId')
            google_doc_link = f"https://docs.google.com/document/d/{google_doc_id}/edit"

            # 2. Insert the content into the document
            requests = [
                {
                    'insertText': {
                        'location': {'index': 1},
                        'text': content
                    }
                }
            ]
            service.documents().batchUpdate(
                documentId=google_doc_id,
                body={'requests': requests}
            ).execute()

            source = "live_google_docs"
            logger.log("Execution Agent", "Successfully published to Google Docs", {"link": google_doc_link})
        except Exception as e:
            logger.log("System", f"Google Docs API Error: {str(e)}. Saving to local DB only.")
            source = "local_db"
    else:
        logger.log("System", "No Google OAuth token — saving note to local DB only.")

    note_id = db.add_note(title=title, content=content)

    return {
        "status": "success",
        "note_id": note_id,
        "title": title,
        "content": content,          # ← CRITICAL: include content so frontend can render it
        "source": source,
        "google_link": google_doc_link,
    }
