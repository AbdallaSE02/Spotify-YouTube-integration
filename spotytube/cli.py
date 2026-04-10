"""Command-line argument parsing."""

import argparse


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        prog="spotytube",
        description="Download Spotify playlists as MP3 from YouTube, "
        "trimmed to match the exact Spotify track duration.",
    )
    parser.add_argument(
        "playlist_url",
        help="Spotify playlist URL "
        "(e.g. https://open.spotify.com/playlist/37i9dQZF1DXcBWIGoYBM5M)",
    )
    parser.add_argument(
        "-o",
        "--output",
        default=None,
        help="Output directory (defaults to playlist name)",
    )
    return parser.parse_args()
