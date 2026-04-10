"""Main entry point: python -m spotytube <playlist_url>"""

import os
import sys

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich.table import Table

from .cli import parse_args
from .downloader import search_and_download
from .spotify import fetch_playlist
from .utils import sanitize_filename, format_duration

console = Console()


def main():
    args = parse_args()

    # Fetch playlist metadata
    console.print("\n[bold cyan]Fetching playlist from Spotify...[/bold cyan]")
    try:
        playlist = fetch_playlist(args.playlist_url)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        sys.exit(1)

    playlist_name = playlist["name"]
    tracks = playlist["tracks"]

    if not tracks:
        console.print("[yellow]Playlist is empty. Nothing to download.[/yellow]")
        sys.exit(0)

    # Display playlist info
    console.print(f"[bold green]Playlist:[/bold green] {playlist_name}")
    console.print(f"[bold green]Tracks:[/bold green]   {len(tracks)}\n")

    # Set up output directory
    output_dir = args.output or sanitize_filename(playlist_name)
    os.makedirs(output_dir, exist_ok=True)

    # Download tracks
    succeeded = 0
    failed = []

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        console=console,
    ) as progress:
        task = progress.add_task("Downloading...", total=len(tracks))

        for track in tracks:
            description = (
                f"[cyan]{track['track_number']:02d}.[/cyan] "
                f"{track['artist']} - {track['title']} "
                f"[dim]({format_duration(track['duration_ms'])})[/dim]"
            )
            progress.update(task, description=description)

            try:
                search_and_download(track, output_dir)
                succeeded += 1
            except Exception as e:
                failed.append((track, str(e)))

            progress.advance(task)

    # Summary
    console.print()
    console.print(
        f"[bold green]Done![/bold green] "
        f"{succeeded}/{len(tracks)} tracks downloaded to [cyan]{output_dir}/[/cyan]"
    )

    if failed:
        console.print(f"\n[bold yellow]Failed tracks ({len(failed)}):[/bold yellow]")
        for track, error in failed:
            console.print(
                f"  [red]x[/red] {track['artist']} - {track['title']}: {error}"
            )


if __name__ == "__main__":
    main()
