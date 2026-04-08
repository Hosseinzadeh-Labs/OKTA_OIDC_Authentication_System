# Okta OIDC Authentication System (FastAPI)

Production-style OAuth 2.0 / OpenID Connect authentication demo built with FastAPI and Okta.

This project demonstrates secure login flow design in a backend service, including authorization code exchange, state validation, cookie-based session handling, and protected profile access.

## Why This Project

- Implements a real OIDC Authorization Code flow against Okta
- Validates `state` to reduce CSRF risk during OAuth redirects
- Exchanges authorization code for tokens via backend-only request
- Fetches authenticated user claims from `/userinfo`
- Uses HTTP-only cookies and explicit logout behavior

## Architecture Overview

1. Client hits `/login`
2. Backend generates a cryptographically secure `state` value
3. User is redirected to Okta authorize endpoint
4. Okta returns to `/callback` with authorization `code` + `state`
5. Backend validates `state`, exchanges `code` for token, and fetches profile
6. Backend creates local session context (cookie + in-memory user store)
7. Authenticated user accesses `/profile`

## API Endpoints

| Method | Route       | Purpose |
|--------|-------------|---------|
| GET    | `/`         | Basic home page |
| GET    | `/login`    | Start OIDC login with Okta |
| GET    | `/callback` | Handle Okta redirect + token exchange |
| GET    | `/profile`  | Return current authenticated user |
| GET    | `/logout`   | Clear auth cookies/session |

## Tech Stack

- Python 3
- FastAPI
- Uvicorn
- Requests
- python-dotenv

## Project Structure

```text
.
├── okta-oauth.py      # FastAPI application and auth flow logic
├── .env.example       # Required environment variable template
├── requirements.txt   # Python dependencies
└── README.md
```

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Update `.env` with your Okta app configuration, then run:

```bash
uvicorn okta-oauth:app --reload
```

Open:

- `http://localhost:8000/`
- `http://localhost:8000/login`

## Environment Variables

| Variable | Required | Example |
|----------|----------|---------|
| `OKTA_CLIENT_ID` | Yes | `0oa...` |
| `OKTA_CLIENT_SECRET` | Yes | `your_secret` |
| `OKTA_DOMAIN` | Yes | `https://your-org.okta.com` |
| `OKTA_REDIRECT_URI` | Yes | `http://localhost:8000/callback` |
| `OKTA_SCOPE` | No | `openid profile email` |

## Security Notes

- `state` token is generated with `secrets.token_urlsafe(...)`
- Callback validates incoming `state` against HTTP-only cookie
- Access token is never sent through query strings
- Session identity is stored in HTTP-only cookie
- `.env` is excluded from git via `.gitignore`

## Current Limitations

- In-memory user store (`users_db`) is not persistent
- Session cookie options are local-dev oriented (`secure=False`)
- No refresh token lifecycle or token revocation flow yet

## Roadmap

- Add persistent database-backed user/session storage
- Enforce HTTPS-only secure cookies in deployment mode
- Add automated tests for auth flow and edge cases
- Add Docker support and CI checks

## Author

Built by Hosseinzadeh Labs as a practical OAuth/OIDC backend authentication project.
