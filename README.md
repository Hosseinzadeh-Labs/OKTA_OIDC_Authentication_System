# OKTA OIDC Authentication System (FastAPI)

A simple OAuth 2.0 / OpenID Connect authentication flow using FastAPI and Okta.

## Features

- Login redirect to Okta authorization endpoint
- OAuth `state` protection using secure random token + cookie validation
- Authorization code exchange for access token
- User profile fetch from Okta `/userinfo`
- Session storage with HTTP-only cookie

## Tech Stack

- Python
- FastAPI
- Requests
- python-dotenv

## Project Structure

- `okta-oauth.py`: main FastAPI app
- `.env.example`: sample environment variables

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Copy `.env.example` to `.env` and set your real Okta values.

## Run

```bash
uvicorn okta-oauth:app --reload
```

Then open:

- Home: `http://localhost:8000/`
- Login: `http://localhost:8000/login`

## Environment Variables

- `OKTA_CLIENT_ID`
- `OKTA_CLIENT_SECRET`
- `OKTA_DOMAIN` (example: `https://your-org.okta.com`)
- `OKTA_REDIRECT_URI` (example: `http://localhost:8000/callback`)
- `OKTA_SCOPE` (example: `openid profile email`)
