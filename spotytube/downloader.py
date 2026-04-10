"""YouTube search, download, audio trimming, and ID3 tagging."""

import os
import tempfile
import uuid

import yt_dlp
from mutagen.easyid3 import EasyID3
from mutagen.id3 import ID3NoHeaderError
from pydub import AudioSegment

from .utils import sanitize_filename


def search_and_download(track: dict, output_dir: str) -> str:
    """Search YouTube for a track, download as MP3, trim, and tag it.

    Args:
        track: Dict with keys: title, artist, album, duration_ms, track_number
        output_dir: Directory to save the final MP3

    Returns:
        Path to the saved MP3 file.

    Raises:
        Exception: If search/download/processing fails.
    """
    query = f"{track['artist']} - {track['title']}"
    filename = sanitize_filename(
        f"{track['track_number']:02d}. {track['artist']} - {track['title']}"
    )
    final_path = os.path.join(output_dir, f"{filename}.mp3")

    # Skip if already downloaded
    if os.path.exists(final_path):
        return final_path

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_base = os.path.join(tmp_dir, str(uuid.uuid4()))

        ydl_opts = {
            "format": "bestaudio/best",
            "postprocessors": [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "320",
                }
            ],
            "outtmpl": f"{tmp_base}.%(ext)s",
            "quiet": True,
            "no_warnings": True,
            "noplaylist": True,
            "default_search": "ytsearch1",
        }

        # Search and download
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([f"ytsearch1:{query}"])

        # Find the downloaded MP3
        tmp_mp3 = f"{tmp_base}.mp3"
        if not os.path.exists(tmp_mp3):
            raise FileNotFoundError(
                f"Downloaded file not found at {tmp_mp3}. "
                "yt-dlp may have failed to convert."
            )

        # Trim to exact Spotify duration
        trim_audio(tmp_mp3, track["duration_ms"])

        # Tag with metadata
        tag_audio(tmp_mp3, track)

        # Move to final location
        os.makedirs(output_dir, exist_ok=True)
        os.rename(tmp_mp3, final_path)

    return final_path


def trim_audio(file_path: str, duration_ms: int) -> None:
    """Trim an MP3 file to the specified duration in milliseconds."""
    audio = AudioSegment.from_mp3(file_path)

    if len(audio) > duration_ms:
        trimmed = audio[:duration_ms]
        trimmed.export(file_path, format="mp3", bitrate="320k")


def tag_audio(file_path: str, track: dict) -> None:
    """Write ID3 metadata tags to an MP3 file."""
    try:
        tags = EasyID3(file_path)
    except ID3NoHeaderError:
        tags = EasyID3()
        tags.save(file_path)
        tags = EasyID3(file_path)

    tags["title"] = track["title"]
    tags["artist"] = track["artist"]
    tags["album"] = track["album"]
    tags["tracknumber"] = str(track["track_number"])
    tags.save()
