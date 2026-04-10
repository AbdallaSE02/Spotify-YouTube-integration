# CLAUDE.md - Project Instructions

## Project Overview
SpotiTube - A Python CLI tool that downloads Spotify playlists as MP3 files from YouTube. Downloads are trimmed to match exact Spotify track durations to remove music video extras (intros, outros, skits).

## Architecture
- **`spotytube/spotify.py`** - Fetches playlist metadata using anonymous Spotify token (no API keys needed)
- **`spotytube/downloader.py`** - YouTube search via yt-dlp, MP3 download, audio trimming (pydub), ID3 tagging (mutagen)
- **`spotytube/cli.py`** - Argument parsing (argparse)
- **`spotytube/__main__.py`** - Main orchestration with rich progress bar
- **`spotytube/utils.py`** - Filename sanitization, duration formatting

## Running the App
```bash
pip install -r requirements.txt
python -m spotytube "https://open.spotify.com/playlist/<id>"
```

## Dependencies
- Python 3.8+, ffmpeg (system)
- requests, yt-dlp, pydub, mutagen, rich

## Coding Conventions
- Python 3.8+ compatible
- No API keys or credentials required - anonymous Spotify access
- Errors on individual tracks are logged and skipped, never crash the whole run
- MP3 files always trimmed to Spotify duration before saving
- ID3 tags always embedded (title, artist, album, track number)

## Key Behaviors
- Playlist URL parsing supports both `open.spotify.com/playlist/...` and `spotify:playlist:...` formats
- Track filenames: `{track_number:02d}. {artist} - {title}.mp3`
- Already-downloaded tracks are skipped (resume support)
- Output directory defaults to playlist name

## Testing
```bash
# Verify imports
python -c "from spotytube import spotify, downloader, utils, cli; print('OK')"

# Run with a small playlist to test end-to-end
python -m spotytube "https://open.spotify.com/playlist/<test-playlist-id>"

# Verify MP3 duration matches Spotify
ffprobe -i "output/01. Artist - Title.mp3" -show_entries format=duration -v quiet
```

## Relevant Skills
- Use `/simplify` after code changes to review for quality and efficiency
- Use GitHub MCP tools (mcp__github__) for PR and issue management on abdallase02/spotify-youtube-integration
