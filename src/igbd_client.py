import os
import time
import requests
from typing import Optional
from dotenv import load_dotenv # type: ignore

load_dotenv()

TWITCH_CLIENT_ID = os.getenv("TWITCH_CLIENT_ID")
TWITCH_CLIENT_SECRET = os.getenv("TWITCH_CLIENT_SECRET")

TOKEN_URL = "https://id.twitch.tv/oauth2/token"
IGDB_GAMES_URL = "https://api.igdb.com/v4/games"

# Cache token
_access_token: Optional[str] = None
_token_expiry: float = 0.0


def get_access_token() -> str:
    global _access_token, _token_expiry

    if _access_token and time.time() < _token_expiry - 60:
        return _access_token

    resp = requests.post(
        TOKEN_URL,
        params={
            "client_id": TWITCH_CLIENT_ID,
            "client_secret": TWITCH_CLIENT_SECRET,
            "grant_type": "client_credentials",
        },
        timeout=10,
    )
    resp.raise_for_status()
    data = resp.json()

    _access_token = data["access_token"]
    _token_expiry = time.time() + data["expires_in"]

    return _access_token


def igdb_request(body: str) -> list:
    token = get_access_token()

    headers = {
        "Client-ID": TWITCH_CLIENT_ID,
        "Authorization": f"Bearer {token}",
    }

    resp = requests.post(IGDB_GAMES_URL, headers=headers, data=body)
    resp.raise_for_status()
    return resp.json()
