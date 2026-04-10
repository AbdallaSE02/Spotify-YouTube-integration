# SpotiTube

Download Spotify playlists as MP3 files from YouTube. Each track is automatically trimmed to match the exact Spotify duration, removing any extra intros/outros from music videos.

**No Spotify API keys or account required** - the app handles authentication automatically.

## Requirements

- Python 3.8+
- [ffmpeg](https://ffmpeg.org/download.html) (required for audio conversion)

## Installation

```bash
# Install ffmpeg (if not already installed)
# macOS:
brew install ffmpeg
# Ubuntu/Debian:
sudo apt install ffmpeg
# Windows: download from https://ffmpeg.org/download.html

# Install Python dependencies
pip install -r requirements.txt
```

## Usage

```bash
python -m spotytube "https://open.spotify.com/playlist/37i9dQZF1DXcBWIGoYBM5M"
```

### Options

```
python -m spotytube <playlist_url> [-o OUTPUT_DIR]

positional arguments:
  playlist_url          Spotify playlist URL

optional arguments:
  -o, --output DIR      Output directory (defaults to playlist name)
```

### Example

```bash
# Download to a custom folder
python -m spotytube "https://open.spotify.com/playlist/37i9dQZF1DXcBWIGoYBM5M" -o my_music

# Download using default folder (named after the playlist)
python -m spotytube "https://open.spotify.com/playlist/37i9dQZF1DXcBWIGoYBM5M"
```

## How It Works

1. Reads all track metadata (title, artist, album, duration) from the Spotify playlist
2. Searches YouTube for each track using `"{artist} - {title}"`
3. Downloads the best audio quality and converts to MP3 (320kbps)
4. Trims the MP3 to match the exact Spotify track duration (removes music video extras)
5. Embeds ID3 metadata tags (title, artist, album, track number)

## License

MIT
