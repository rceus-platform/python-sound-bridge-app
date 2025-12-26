from flask import Blueprint, jsonify, request

from sound_bridge.csv_data import get_platform_accounts_by_platform
from sound_bridge.integrations.spotify_client import SpotifyClient

spotify_liked_bp = Blueprint("spotify_liked", __name__, url_prefix="/spotify")


@spotify_liked_bp.route("/liked-songs", methods=["GET"])
def get_liked_songs():
    # Check for token in query params for testing
    test_token = request.args.get("token")
    if test_token:
        # Use test token directly
        client = SpotifyClient(test_token)
    else:
        # Check for stored account
        accounts = get_platform_accounts_by_platform("spotify")
        if accounts:
            account = accounts[0]
            client = SpotifyClient(account["access_token"])
        else:
            return jsonify(
                {
                    "error": "No Spotify account connected. Use /auth/spotify/get-app-token for app token (limited access) or authenticate properly for user data"
                }
            ), 400

    liked_songs = []
    limit = 50
    offset = 0

    while True:
        try:
            response = client.get_liked_tracks(limit=limit, offset=offset)

            # Check if the response contains an error
            if "error" in response:
                return jsonify(
                    {
                        "error": f"Spotify API Error: {response['error'].get('message', 'Unknown error')}",
                        "status_code": response["error"].get("status", "Unknown"),
                        "note": "App tokens from client credentials cannot access user-specific data like liked songs. You need user authorization.",
                    }
                ), 400

            items = response.get("items", [])
            if not items:
                break

            for item in items:
                track = item.get("track")
                if not track:
                    continue

                liked_songs.append(
                    {
                        "spotify_track_id": track.get("id"),
                        "name": track.get("name"),
                        "artists": [a["name"] for a in track.get("artists", [])],
                        "album": track.get("album", {}).get("name"),
                        "duration_ms": track.get("duration_ms"),
                        "isrc": track.get("external_ids", {}).get("isrc"),
                    }
                )

            offset += limit

        except Exception as e:
            return jsonify(
                {
                    "error": f"Request failed: {str(e)}",
                    "note": "This is expected with app tokens. User tokens are required for liked songs.",
                }
            ), 500

    return jsonify(
        {
            "total": len(liked_songs),
            "items": liked_songs,
        }
    )
