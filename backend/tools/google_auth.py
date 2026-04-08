import os
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

# If modifying these scopes, delete the file token.json.
SCOPES = [
    'https://www.googleapis.com/auth/calendar.events',
    'https://www.googleapis.com/auth/tasks',
    'https://www.googleapis.com/auth/documents'
]

def get_credentials():
    """
    Returns Google OAuth2 credentials or raises an exception if credentials
    cannot be obtained non-interactively (e.g., no token.json and no browser).
    Use get_credentials_safe() for server contexts.
    """
    creds = None
    token_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'token.json')
    credentials_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'credentials.json')

    if os.path.exists(token_path):
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
            # Save refreshed credentials
            with open(token_path, 'w') as token:
                token.write(creds.to_json())
        else:
            if not os.path.exists(credentials_path):
                raise FileNotFoundError(
                    f"Missing {credentials_path}. Please download it from GCP and place it in the backend folder."
                )
            flow = InstalledAppFlow.from_client_secrets_file(credentials_path, SCOPES)
            creds = flow.run_local_server(port=0)
            with open(token_path, 'w') as token:
                token.write(creds.to_json())

    return creds


def get_credentials_safe():
    """
    Returns Google OAuth2 credentials, or None if they cannot be obtained
    without user interaction. Safe to call from a web server context —
    will never block waiting for browser input.
    """
    try:
        creds = None
        token_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'token.json')

        if not os.path.exists(token_path):
            # No token file — can't authenticate non-interactively
            return None

        creds = Credentials.from_authorized_user_file(token_path, SCOPES)

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
                # Save refreshed token
                with open(token_path, 'w') as token:
                    token.write(creds.to_json())
            else:
                return None

        return creds
    except Exception:
        return None
