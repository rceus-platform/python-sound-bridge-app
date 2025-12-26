import requests

SPOTIFY_API_BASE = "https://api.spotify.com/v1"


class SpotifyClient:
    def __init__(self, access_token: str):
        self.headers = {"Authorization": f"Bearer {access_token}"}

    def get_liked_tracks(self, limit=50, offset=0):
        return requests.get(
            f"{SPOTIFY_API_BASE}/me/tracks",
            headers=self.headers,
            params={"limit": limit, "offset": offset},
            timeout=10,
        ).json()

    def get_playlists(self):
        return requests.get(
            f"{SPOTIFY_API_BASE}/me/playlists",
            headers=self.headers,
            timeout=10,
        ).json()
