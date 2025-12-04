import requests
import os
from dotenv import load_dotenv # type: ignore

load_dotenv()

CLIENT_ID = os.getenv("TWITCH_CLIENT_ID")
CLIENT_SECRET = os.getenv("TWITCH_CLIENT_SECRET")

# 1. Get token manually
TOKEN_URL = "https://id.twitch.tv/oauth2/token"

def get_token():
    resp = requests.post(
        TOKEN_URL,
        params={
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "grant_type": "client_credentials",
        },
    )
    print("TOKEN RESPONSE:", resp.status_code)
    print(resp.json())
    return resp.json()["access_token"]

# 2. Call IGDB games endpoint
def test_games(token):
    url = "https://api.igdb.com/v4/games"
    headers = {
        "Client-ID": CLIENT_ID,
        "Authorization": f"Bearer {token}",
    }
    body = """
        fields name, summary, rating;
        limit 5;
    """

    resp = requests.post(url, headers=headers, data=body)
    print("\nGAMES RESPONSE:", resp.status_code)
    print(resp.json())

if __name__ == "__main__":
    token = get_token()
    test_games(token)
