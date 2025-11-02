from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import RedirectResponse
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from requests import Session
from starlette.requests import Request
from ..schemas import GoogleEvent
import os
import pickle
from ..database import get_db
from ..models import User
from .auth_dependency import get_current_user
import urllib.parse

router = APIRouter(prefix="/calendar", tags=["Calendar"])

# -----------------------------
# CONFIG
# -----------------------------
os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"  # only for local dev
CLIENT_SECRETS_FILE = "client_secret.json"
SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]
REDIRECT_URI = "http://localhost:8000/calendar/oauth2callback"


# -----------------------------
# Helper function: store per-user credentials
# -----------------------------
def get_credentials_path(user_id: int) -> str:
    return f"credentials_user_{user_id}.pkl"


# -----------------------------
# 1️⃣ Google OAuth Login Endpoint
# -----------------------------
@router.get("/google_login")
def google_login(token: str = Query(...), db: Session = Depends(get_db)):
    current_user = get_current_user(token=token, db=db)

    flow = Flow.from_client_secrets_file(
        CLIENT_SECRETS_FILE,
        scopes=SCOPES,
        redirect_uri=REDIRECT_URI
    )

    # Pass JWT in state (Google will send it back to /oauth2callback)
    auth_url, state = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent",
        state=token
    )

    return RedirectResponse(auth_url)


# -----------------------------
# 2️⃣ OAuth2 Callback Endpoint
# -----------------------------
@router.get("/oauth2callback")
def oauth2callback(request: Request, state: str = Query(...), db: Session = Depends(get_db)):
    # Decode token from state
    token = state
    current_user = get_current_user(token=token, db=db)

    flow = Flow.from_client_secrets_file(
        CLIENT_SECRETS_FILE,
        scopes=SCOPES,
        redirect_uri="http://localhost:8000/calendar/oauth2callback"
    )

    # Use full URL returned by Google to fetch credentials
    flow.fetch_token(authorization_response=str(request.url))
    credentials = flow.credentials

    # Save credentials per user
    with open(get_credentials_path(current_user.id), "wb") as f:
        pickle.dump(credentials, f)

    # Redirect to frontend
    return RedirectResponse(url="http://localhost:8080/dashboard/calendar")


# -----------------------------
# 3️⃣ Fetch Upcoming Google Events
# -----------------------------
@router.get("/events", response_model=List[GoogleEvent])
def get_google_events(current_user: User = Depends(get_current_user)):
    cred_path = get_credentials_path(current_user.id)
    if not os.path.exists(cred_path):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Google Calendar not authorized")

    with open(cred_path, "rb") as f:
        credentials = pickle.load(f)

    service = build("calendar", "v3", credentials=credentials)
    events_result = service.events().list(
        calendarId="primary",
        maxResults=10,
        singleEvents=True,
        orderBy="startTime",
    ).execute()

    events = events_result.get("items", [])
    simplified_events = [
        {
            "id": e.get("id"),
            "summary": e.get("summary"),
            "start": e.get("start"),
            "end": e.get("end"),
        }
        for e in events
    ]

    return simplified_events
