"""Fetch Spotify playlist metadata without API credentials."""

import re
from urllib.parse import urlparse, parse_qs

import requests

_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)

_API_BASE = "https://api.spotify.com/v1"


def parse_playlist_id(url: str) -> str:
    """Extract playlist ID from a Spotify URL or URI.

    Supports:
        https://open.spotify.com/playlist/37i9dQZF1DXcBWIGoYBM5M
        https://open.spotify.com/playlist/37i9dQZF1DXcBWIGoYBM5M?si=abc123
        spotify:playlist:37i9dQZF1DXcBWIGoYBM5M
    """
    url = url.strip()

    # Handle Spotify URI format
    if url.startswith("spotify:playlist:"):
        return url.split(":")[-1]

    # Handle URL format
    parsed = urlparse(url)
    path_parts = parsed.path.strip("/").split("/")

    if "playlist" in path_parts:
        idx = path_parts.index("playlist")
        if idx + 1 < len(path_parts):
            return path_parts[idx + 1]

    raise ValueError(
        f"Could not extract playlist ID from: {url}\n"
        "Expected format: https://open.spotify.com/playlist/<id> "
        "or spotify:playlist:<id>"
    )


def get_anonymous_token() -> str:
    """Get an anonymous Spotify access token (no API credentials needed)."""
    session = requests.Session()
    session.headers["User-Agent"] = _USER_AGENT

    # Visit Spotify to establish session cookies
    session.get("https://open.spotify.com/")

    # Request anonymous access token
    resp = session.get(
        "https://open.spotify.com/get_access_token",
        params={"reason": "transport", "productType": "web_player"},
    )
    resp.raise_for_status()

    data = resp.json()
    token = data.get("accessToken")
    if not token:
        raise RuntimeError(
            "Failed to get anonymous Spotify token. "
            "Spotify may have changed their authentication flow."
        )
    return token


def fetch_playlist(playlist_url: str) -> dict:
    """Fetch playlist name and all tracks from a Spotify playlist URL.

    Returns:
        {
            "name": "Playlist Name",
            "tracks": [
                {
                    "title": "Song Title",
                    "artist": "Artist Name",
                    "album": "Album Name",
                    "duration_ms": 210000,
                    "track_number": 1,
                },
                ...
            ]
        }
    """
    playlist_id = parse_playlist_id(playlist_url)
    token = get_anonymous_token()

    headers = {
        "Authorization": f"Bearer {token}",
        "User-Agent": _USER_AGENT,
    }

    # Fetch playlist details (name)
    resp = requests.get(
        f"{_API_BASE}/playlists/{playlist_id}",
        headers=headers,
        params={"fields": "name"},
    )
    resp.raise_for_status()
    playlist_name = resp.json()["name"]

    # Fetch all tracks with pagination
    tracks = []
    offset = 0
    limit = 100

    while True:
        resp = requests.get(
            f"{_API_BASE}/playlists/{playlist_id}/tracks",
            headers=headers,
            params={
                "offset": offset,
                "limit": limit,
                "fields": "items(track(name,artists(name),album(name),duration_ms)),total",
            },
        )
        resp.raise_for_status()
        data = resp.json()

        for item in data["items"]:
            track = item.get("track")
            if not track:
                continue  # Skip empty/removed tracks

            artists = ", ".join(a["name"] for a in track["artists"])
            tracks.append(
                {
                    "title": track["name"],
                    "artist": artists,
                    "album": track["album"]["name"],
                    "duration_ms": track["duration_ms"],
                    "track_number": len(tracks) + 1,
                }
            )

        offset += limit
        if offset >= data.get("total", 0):
            break

    return {"name": playlist_name, "tracks": tracks}
