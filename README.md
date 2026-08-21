# YouTube Music Playlist Copier

A small Windows-friendly Python desktop app that turns a YouTube Music playlist URL into a clean list of songs.

## Features

- Paste a YouTube Music playlist URL
- Fetch songs without downloading audio/video
- Preserve playlist order
- Remove exact duplicate entries
- Copy all song names to the clipboard
- Optional `Song — Artist` format
- Export TXT
- Export CSV (opens cleanly in Excel)

## Setup

Install Python 3.10+ first.

Open Command Prompt in this folder and run:

```bat
python -m pip install -r requirements.txt
python ytmusic_playlist_copier.py
```

On Windows, you can also double-click `run.bat`.

## Updating yt-dlp

YouTube changes over time. If playlist extraction stops working:

```bat
python -m pip install -U yt-dlp
```

## Notes

This tool only reads playlist metadata. It does not download or save the music itself.

Private playlists may require authentication/cookies and may not work with the default setup.
