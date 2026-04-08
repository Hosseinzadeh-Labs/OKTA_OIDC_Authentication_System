from fastapi import FastAPI, Response, Request, HTTPException
from fastapi.responses import RedirectResponse, HTMLResponse, JSONResponse
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
import requests
import secrets
import os
from urllib.parse import urlencode




app = FastAPI()
load_dotenv()

client_id = os.getenv("OKTA_CLIENT_ID")
client_secret = os.getenv("OKTA_CLIENT_SECRET")
okta_domain = (os.getenv("OKTA_DOMAIN") or "").rstrip("/")
redirect_uri = os.getenv("OKTA_REDIRECT_URI")
scope = os.getenv("OKTA_SCOPE", "openid profile email")

users_db = {}


def ensure_okta_settings() -> None:
    missing = []
    if not client_id:
        missing.append("OKTA_CLIENT_ID")
    if not client_secret:
        missing.append("OKTA_CLIENT_SECRET")
    if not okta_domain:
        missing.append("OKTA_DOMAIN")
    if not redirect_uri:
        missing.append("OKTA_REDIRECT_URI")
    if missing:
        raise HTTPException(
            status_code=500,
            detail=f"Missing required environment variables: {', '.join(missing)}",
        )


@app.get("/")
def home():
    return HTMLResponse("""
         <h2> Welcome</h2>
         <a href="/login"> login with OKTA</a>
""")


@app.get("/login")
def login():
    ensure_okta_settings()
    state = secrets.token_urlsafe(16)
    params = {
        "client_id": client_id,
        "response_type": "code",
        "scope": scope,
        "redirect_uri": redirect_uri,
        "prompt": "login",
        "state": state,
    }
    authorize_url = f"{okta_domain}/oauth2/default/v1/authorize?{urlencode(params)}"
    response = RedirectResponse(authorize_url)
    response.set_cookie(
        key="oauth_state",
        value=state,
        httponly=True,
        secure=False,
        samesite="lax",
    )
    return response


@app.get("/callback")
def callback(request: Request):
    ensure_okta_settings()
    code = request.query_params.get("code")
    state = request.query_params.get("state")
    cookie_state = request.cookies.get("oauth_state")
    if not code:
        raise HTTPException(status_code=400, detail="Missing authorization code")
    if not state or not cookie_state or not secrets.compare_digest(state, cookie_state):
        raise HTTPException(status_code=400, detail="Invalid OAuth state")

    token_url = f"{okta_domain}/oauth2/default/v1/token"

    data = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": redirect_uri,
        "client_id": client_id,
        "client_secret": client_secret,
    }
    token_response = requests.post(token_url, data=data, timeout=10)
    if token_response.status_code != 200:
        raise HTTPException(
            status_code=401,
            detail=f"Token exchange failed: {token_response.text}",
        )

    tokens = token_response.json()
    access_token = tokens.get("access_token")
    if not access_token:
        raise HTTPException(status_code=401, detail="Missing access token in response")

    userinfo_url = f"{okta_domain}/oauth2/default/v1/userinfo"
    userinfo_response = requests.get(
        userinfo_url,
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=10,
    )
    if userinfo_response.status_code != 200:
        raise HTTPException(
            status_code=401,
            detail=f"Failed to fetch user profile: {userinfo_response.text}",
        )

    profile_data = userinfo_response.json()
    email = profile_data.get("email") or profile_data.get("preferred_username")
    name = profile_data.get("name")
    sub = profile_data.get("sub")
    if not email or not sub:
        raise HTTPException(status_code=401, detail="Missing required profile fields")

    if email not in users_db:
        users_db[email] = {
            "id": sub,
            "email": email,
            "name": name,
        }

    response = JSONResponse(content={"message":"logged in"})
    response.set_cookie(
        key="user",
        value=email,
        httponly=True,
        secure=False,
        samesite="lax",
    )
    response.delete_cookie("oauth_state")
    return response



def get_current_user(request :Request):
    user_email=request.cookies.get("user")
    if not user_email or user_email not in users_db:
        return None
    return users_db[user_email]

@app.get("/profile")
def profile(request :Request):
    user = get_current_user(request)
    if not user:
        return {"error":"not logged in"}
    return user

@app.get("/logout")
def logout():
    response = JSONResponse(content={"message":"logged out"})
    response.delete_cookie("user")
    response.delete_cookie("oauth_state")
    return response
    
