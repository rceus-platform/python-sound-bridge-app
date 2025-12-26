import base64
import secrets
from datetime import datetime, timedelta
from urllib.parse import urlencode

import requests
from flask import Blueprint, jsonify, redirect, request

from config.settings import settings
from sound_bridge.csv_data import (
    create_platform_account,
    create_user,
    get_platform_account,
    get_user_by_email,
    update_platform_account,
)

spotify_auth_bp = Blueprint("spotify_auth", __name__, url_prefix="/auth/spotify")

SPOTIFY_AUTH_URL = "https://accounts.spotify.com/authorize"
SPOTIFY_TOKEN_URL = "https://accounts.spotify.com/api/token"
SPOTIFY_ME_URL = "https://api.spotify.com/v1/me"

SPOTIFY_SCOPES = [
    "user-library-read",
    "playlist-read-private",
    "playlist-read-collaborative",
    "playlist-modify-private",
    "playlist-modify-public",
]


def _build_auth_url():
    state = secrets.token_urlsafe(16)

    params = {
        "response_type": "code",
        "client_id": settings.SPOTIFY_CLIENT_ID,
        "scope": " ".join(SPOTIFY_SCOPES),
        "redirect_uri": settings.SPOTIFY_REDIRECT_URI,
        "state": state,
    }

    return f"{SPOTIFY_AUTH_URL}?{urlencode(params)}"


def _exchange_code_for_token(code: str) -> dict:
    auth_header = base64.b64encode(
        f"{settings.SPOTIFY_CLIENT_ID}:{settings.SPOTIFY_CLIENT_SECRET}".encode()
    ).decode()

    headers = {
        "Authorization": f"Basic {auth_header}",
        "Content-Type": "application/x-www-form-urlencoded",
    }

    data = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": settings.SPOTIFY_REDIRECT_URI,
    }

    response = requests.post(
        SPOTIFY_TOKEN_URL,
        headers=headers,
        data=data,
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


def _get_spotify_profile(access_token: str) -> dict:
    headers = {"Authorization": f"Bearer {access_token}"}

    response = requests.get(
        SPOTIFY_ME_URL,
        headers=headers,
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


@spotify_auth_bp.route("/login", methods=["GET"])
def spotify_login():
    auth_url = _build_auth_url()
    return redirect(auth_url)


@spotify_auth_bp.route("/get-app-token", methods=["GET"])
def get_app_token():
    """Get app-level access token using client credentials (for public data only)"""
    if not settings.SPOTIFY_CLIENT_ID or not settings.SPOTIFY_CLIENT_SECRET:
        return jsonify({"error": "Spotify credentials not configured"}), 400

    auth_header = base64.b64encode(
        f"{settings.SPOTIFY_CLIENT_ID}:{settings.SPOTIFY_CLIENT_SECRET}".encode()
    ).decode()

    headers = {
        "Authorization": f"Basic {auth_header}",
        "Content-Type": "application/x-www-form-urlencoded",
    }

    data = {"grant_type": "client_credentials"}

    try:
        response = requests.post(
            "https://accounts.spotify.com/api/token",
            headers=headers,
            data=data,
            timeout=10,
        )
        response.raise_for_status()
        token_data = response.json()

        return jsonify(
            {
                "access_token": token_data["access_token"],
                "token_type": token_data["token_type"],
                "expires_in": token_data["expires_in"],
                "message": "This token can only access public Spotify data, not user-specific data like liked songs",
            }
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@spotify_auth_bp.route("/exchange-token", methods=["POST"])
def exchange_token():
    """Exchange authorization code for access token"""
    data = request.get_json()
    code = data.get("code")

    if not code:
        return jsonify({"error": "code required"}), 400

    try:
        token_data = _exchange_code_for_token(code)
        return jsonify(
            {
                "access_token": token_data["access_token"],
                "refresh_token": token_data.get("refresh_token"),
                "expires_in": token_data.get("expires_in"),
                "message": "Use the access_token in: GET /spotify/liked-songs?token=YOUR_TOKEN",
            }
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 400
